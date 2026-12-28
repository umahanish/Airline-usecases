"""Delay prediction, live: consume flight events, keep online features, score, publish predictions.

  flight-events stream ──► validate ──► online features (Redis) ──► model ──► delay-predictions stream
                              │                                              └─► prediction:<flight>
                              └─► dead-letter stream (bad events, with the reason)

HTTP on port 8081:
  GET  /health            model version, stream lag, Redis status
  POST /predict           score one feature row (the operations centre's "what if")
  GET  /flights           the flights most likely to run late, highest risk first
  GET  /flights/{id}      one flight's latest prediction and the features it used
  POST /reload            load the current production model now (it also checks every 60 seconds)

Tier 4 (decision support): the operations centre decides what to do with an alert.
Run:  python -m airline_ai.delay_service
"""

from __future__ import annotations

import json
import os
import threading
import time
from typing import Any

from .config import settings
from .features import FLIGHT_FEATURES, vector
from .registry import Registry
from .store import get_json, redis_client, set_json
from .web import Router, log, serve

EVENTS, PREDICTIONS, DEAD_LETTER, GROUP = "flight-events", "delay-predictions", "dead-letter", "delay-scorer"


def risk_band(p: float, threshold: float) -> str:
    if p >= max(0.6, threshold):
        return "likely delayed"
    if p >= threshold:
        return "possible delay"
    return "on time expected"


class DelayService:
    def __init__(self, redis: Any, registry: Registry) -> None:
        self.redis = redis
        self.registry = registry
        self.model: Any = None
        self.version: dict[str, Any] | None = None
        self.lock = threading.Lock()
        self.scored = 0
        self.rejected = 0
        self.consumer_ok: bool | None = None  # None: no stream configured (unit tests, /predict only)

    # --- model ------------------------------------------------------------------------------
    def reload(self) -> bool:
        try:
            current = self.registry.get("delay")
            if current and (self.version is None or current["version"] != self.version["version"]):
                model, version = self.registry.load("delay")
                with self.lock:
                    self.model, self.version = model, version
                log("model_loaded", model="delay", version=version["version"])
                return True
        except (LookupError, RuntimeError, OSError) as exc:
            log("model_not_loaded", model="delay", reason=str(exc))
        return False

    def score(self, row: dict[str, Any]) -> dict[str, Any]:
        with self.lock:
            model, version = self.model, self.version
        if model is None or version is None:
            raise LookupError("no production delay model yet: run the training job (lab 2)")
        x = vector(row, FLIGHT_FEATURES)
        p = float(model.predict_proba([x])[0][1])
        threshold = float(version["metrics"]["alert_threshold"])
        return {
            "p_delay_15": round(p, 4),
            "alert": p >= threshold,
            "band": risk_band(p, threshold),
            "model_version": version["version"],
        }

    # --- stream -------------------------------------------------------------------------------
    def handle_event(self, fields: dict[str, str]) -> dict[str, Any] | None:
        try:
            event = json.loads(fields["data"])
            flight_id = str(event["flight_id"])
            result = self.score(event)
        except (KeyError, ValueError) as exc:
            self.rejected += 1
            self.redis.xadd(DEAD_LETTER, {"source": EVENTS, "reason": str(exc)[:200], "data": fields.get("data", "")[:2000]}, maxlen=10000)
            return None
        features = {k: event[k] for k in FLIGHT_FEATURES}
        set_json(self.redis, f"features:flight:{flight_id}", features)
        prediction = {"flight_id": flight_id, "destination": event.get("destination", ""), **result, "ts": round(time.time())}
        set_json(self.redis, f"prediction:{flight_id}", prediction)
        self.redis.xadd(PREDICTIONS, {"data": json.dumps(prediction)}, maxlen=100000)
        self.scored += 1
        return prediction

    def consume_forever(self) -> None:
        try:
            self.redis.xgroup_create(EVENTS, GROUP, id="0", mkstream=True)
        except Exception as exc:  # noqa: BLE001 - BUSYGROUP means the group exists already
            if "BUSYGROUP" not in str(exc):
                raise
        consumer = os.getenv("HOSTNAME", "scorer-1")  # each pod is its own consumer in the group
        while True:
            if self.model is None:
                time.sleep(5)
                self.reload()
                continue
            try:
                # Block for at most 2 s, well inside the Redis client's socket timeout.
                batches = self.redis.xreadgroup(GROUP, consumer, {EVENTS: ">"}, count=100, block=2000)
                for _, entries in batches or []:
                    for entry_id, fields in entries:
                        self.handle_event(fields)
                        self.redis.xack(EVENTS, GROUP, entry_id)
                self.consumer_ok = True
            except Exception as exc:  # noqa: BLE001 - keep consuming after a Redis hiccup
                self.consumer_ok = False
                log("consumer_error", error=type(exc).__name__, detail=str(exc)[:200])
                time.sleep(2)

    def lag(self) -> int | None:
        try:
            groups = self.redis.xinfo_groups(EVENTS)
            return next((int(g.get("lag") or 0) for g in groups if g["name"] == GROUP), None)
        except Exception:  # noqa: BLE001 - no stream yet
            return None


def build_router(svc: DelayService) -> Router:
    r = Router()

    @r.get("/health")
    def health(_: dict[str, Any], __: dict[str, str]) -> tuple[int, Any]:
        ready = svc.model is not None and svc.consumer_ok is not False
        return (200 if ready else 503), {
            "status": "ok" if ready else "waiting for a production model",
            "model_version": svc.version["version"] if svc.version else None,
            "redis": svc.redis.ping(),
            "scored": svc.scored,
            "rejected": svc.rejected,
            "stream_lag": svc.lag(),
            "consumer_ok": svc.consumer_ok,
        }

    @r.post("/predict")
    def predict(body: dict[str, Any], _: dict[str, str]) -> tuple[int, Any]:
        return 200, svc.score(body)

    @r.get("/flights")
    def flights(_: dict[str, Any], __: dict[str, str]) -> tuple[int, Any]:
        rows = [get_json(svc.redis, k) for k in svc.redis.scan_iter(match="prediction:*")]
        rows = sorted((x for x in rows if x), key=lambda x: -x["p_delay_15"])
        return 200, {"flights": rows[:20], "total": len(rows)}

    @r.get("/flights/{flight_id}")
    def flight(_: dict[str, Any], params: dict[str, str]) -> tuple[int, Any]:
        pred = get_json(svc.redis, f"prediction:{params['flight_id']}")
        if pred is None:
            return 404, {"error": f"no prediction for {params['flight_id']} yet"}
        return 200, {**pred, "features": get_json(svc.redis, f"features:flight:{params['flight_id']}")}

    @r.post("/reload")
    def reload(_: dict[str, Any], __: dict[str, str]) -> tuple[int, Any]:
        changed = svc.reload()
        return 200, {"reloaded": changed, "model_version": svc.version["version"] if svc.version else None}

    return r


def main() -> None:
    s = settings()
    svc = DelayService(redis_client(s.redis_url), Registry(s.models_dir))
    svc.reload()
    if s.redis_url:
        threading.Thread(target=svc.consume_forever, daemon=True, name="consumer").start()

    def watch() -> None:  # pick up a newly promoted model without a restart
        while True:
            time.sleep(60)
            svc.reload()

    threading.Thread(target=watch, daemon=True, name="model-watch").start()
    serve(build_router(svc), int(os.getenv("PORT", "8081")), "delay-service")


if __name__ == "__main__":
    main()
