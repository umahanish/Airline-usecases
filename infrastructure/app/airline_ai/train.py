"""Train, evaluate and register the two classic ML models: delay prediction and no-show forecasting.

Each run: read the lake, check the columns, split by time, train a gradient-boosted model, calibrate
its probabilities, turn its errors into money, compare it with the simple rule people use today, and
register the version with its metrics, gate result, data hash and feature profile.

All money figures are ILLUSTRATIVE practice numbers, not benchmarks. Change them in COSTS.

Run:  python -m airline_ai.train --model all --promote
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import os
import time
from typing import Any

from .config import settings
from .features import BOOKING_FEATURES, FLIGHT_FEATURES, check_columns, vector
from .registry import Registry

# ILLUSTRATIVE costs, in US dollars, for the money view of each model's errors.
COSTS = {
    "delay_missed": 3000.0,      # a delay nobody acted on early: missed connections, crew overtime
    "delay_false_alert": 400.0,  # the operations centre acted on a delay that did not happen
    "empty_seat": 250.0,         # a seat that flew empty because the no-show forecast was too low
    "denied_boarding": 900.0,    # a passenger denied boarding because the forecast was too high
}

# The evaluation gate. A model that misses any line is registered but cannot be promoted.
GATES = {
    "delay": {"auc_min": 0.70, "calibration_error_max": 0.05, "must_beat_rule": True},
    "noshow": {"auc_min": 0.65, "calibration_error_max": 0.05, "must_beat_rule": True},
}


def read_csv(path: str) -> tuple[list[str], list[dict[str, str]]]:
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        rows = list(reader)
        return list(reader.fieldnames or []), rows


def file_sha256(path: str) -> str:
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def calibration_error(y: list[int], p: list[float], bins: int = 10) -> float:
    """Expected calibration error: how far predicted probabilities are from what happened."""
    total, err = len(y), 0.0
    for b in range(bins):
        lo, hi = b / bins, (b + 1) / bins
        idx = [i for i, v in enumerate(p) if lo <= v < hi or (b == bins - 1 and v == 1.0)]
        if idx:
            err += len(idx) / total * abs(sum(p[i] for i in idx) / len(idx) - sum(y[i] for i in idx) / len(idx))
    return err


def profile(rows: list[list[float]], names: tuple[str, ...], bins: int = 10) -> dict[str, Any]:
    """Quantile bin edges and shares per feature: the reference the drift monitor compares against."""
    out: dict[str, Any] = {}
    for j, name in enumerate(names):
        col = sorted(r[j] for r in rows)
        edges = sorted({col[int(len(col) * k / bins)] for k in range(1, bins)})
        counts = [0] * (len(edges) + 1)
        for v in col:
            counts[sum(v > e for e in edges)] += 1
        out[name] = {"edges": edges, "shares": [c / len(col) for c in counts]}
    return out


def _fit(x_train: list[list[float]], y_train: list[int]) -> Any:
    from sklearn.calibration import CalibratedClassifierCV
    from sklearn.ensemble import HistGradientBoostingClassifier

    base = HistGradientBoostingClassifier(max_iter=200, learning_rate=0.08, max_leaf_nodes=31, random_state=7)
    # Calibrated probabilities matter here: the operations centre and revenue management act on them.
    model = CalibratedClassifierCV(estimator=base, method="isotonic", cv=3)
    model.fit(x_train, y_train)
    return model


def _split(n: int) -> tuple[slice, slice]:
    cut = int(n * 0.8)  # the rows are in time order: train on the past, test on the most recent
    return slice(0, cut), slice(cut, n)


def train_delay(lake: str, scenario: str) -> tuple[Any, dict[str, float], dict[str, Any], str, dict[str, Any]]:
    from sklearn.metrics import brier_score_loss, roc_auc_score

    path = os.path.join(lake, "flights", f"{scenario}.csv")
    header, rows = read_csv(path)
    check_columns(header, FLIGHT_FEATURES)
    x = [vector(r, FLIGHT_FEATURES) for r in rows]
    y = [int(r["delayed_15"]) for r in rows]
    tr, te = _split(len(rows))
    model = _fit(x[tr], y[tr])
    p = [float(v) for v in model.predict_proba(x[te])[:, 1]]
    y_te = y[te]

    # Money view: pick the alert threshold that costs least, then compare with today's rule
    # ("alert when the inbound aircraft is later than the turnaround buffer").
    def cost(alerts: list[int]) -> float:
        missed = sum(1 for a, t in zip(alerts, y_te) if t == 1 and a == 0)
        false = sum(1 for a, t in zip(alerts, y_te) if t == 0 and a == 1)
        return missed * COSTS["delay_missed"] + false * COSTS["delay_false_alert"]

    best_t = min((t / 100 for t in range(5, 95)), key=lambda t: cost([int(v >= t) for v in p]))
    model_cost = cost([int(v >= best_t) for v in p])
    rule = [int(float(r["inbound_delay_min"]) > float(r["turnaround_buffer_min"])) for r in rows[te]]
    rule_cost = cost(rule)
    per_1000 = 1000 / len(y_te)
    metrics = {
        "auc": round(roc_auc_score(y_te, p), 4),
        "brier": round(brier_score_loss(y_te, p), 4),
        "calibration_error": round(calibration_error(y_te, p), 4),
        "alert_threshold": best_t,
        "cost_per_1000_flights_model_usd": round(model_cost * per_1000),
        "cost_per_1000_flights_rule_usd": round(rule_cost * per_1000),
        "delay_rate_test": round(sum(y_te) / len(y_te), 4),
    }
    params = {"scenario": scenario, "rows": len(rows), "test_rows": len(y_te), "costs_usd_illustrative": COSTS}
    return model, metrics, profile(x[tr], FLIGHT_FEATURES), file_sha256(path), params


def train_noshow(lake: str, scenario: str) -> tuple[Any, dict[str, float], dict[str, Any], str, dict[str, Any]]:
    from sklearn.metrics import brier_score_loss, roc_auc_score

    path = os.path.join(lake, "bookings", f"{scenario}.csv")
    header, rows = read_csv(path)
    check_columns(header, BOOKING_FEATURES)
    x = [vector(r, BOOKING_FEATURES) for r in rows]
    y = [int(r["no_show"]) for r in rows]
    tr, te = _split(len(rows))
    model = _fit(x[tr], y[tr])
    p = [float(v) for v in model.predict_proba(x[te])[:, 1]]
    y_te = y[te]

    # Money view at flight level: overbook by the forecast number of no-shows (rounded down).
    # Today's rule: one average no-show rate for every flight, from the training data.
    avg_rate = sum(y[tr]) / len(y[tr])
    flights: dict[str, dict[str, float]] = {}
    for r, prob, actual in zip(rows[te], p, y_te):
        f = flights.setdefault(r["flight_id"], {"model": 0.0, "rule": 0.0, "actual": 0.0})
        f["model"] += prob
        f["rule"] += avg_rate
        f["actual"] += actual

    def cost(key: str) -> float:
        total = 0.0
        for f in flights.values():
            overbook, actual = int(f[key]), f["actual"]
            total += max(0.0, actual - overbook) * COSTS["empty_seat"] + max(0.0, overbook - actual) * COSTS["denied_boarding"]
        return total

    metrics = {
        "auc": round(roc_auc_score(y_te, p), 4),
        "brier": round(brier_score_loss(y_te, p), 4),
        "calibration_error": round(calibration_error(y_te, p), 4),
        "flight_mae_model": round(sum(abs(f["model"] - f["actual"]) for f in flights.values()) / len(flights), 3),
        "flight_mae_rule": round(sum(abs(f["rule"] - f["actual"]) for f in flights.values()) / len(flights), 3),
        "cost_per_flight_model_usd": round(cost("model") / len(flights), 1),
        "cost_per_flight_rule_usd": round(cost("rule") / len(flights), 1),
        "noshow_rate_test": round(sum(y_te) / len(y_te), 4),
    }
    params = {"scenario": scenario, "rows": len(rows), "test_flights": len(flights), "costs_usd_illustrative": COSTS}
    return model, metrics, profile(x[tr], BOOKING_FEATURES), file_sha256(path), params


def gate(name: str, m: dict[str, float]) -> dict[str, Any]:
    g = GATES[name]
    reasons = []
    if m["auc"] < g["auc_min"]:
        reasons.append(f"AUC {m['auc']} < {g['auc_min']}")
    if m["calibration_error"] > g["calibration_error_max"]:
        reasons.append(f"calibration error {m['calibration_error']} > {g['calibration_error_max']}")
    if g["must_beat_rule"]:
        model_cost = m.get("cost_per_1000_flights_model_usd", m.get("cost_per_flight_model_usd"))
        rule_cost = m.get("cost_per_1000_flights_rule_usd", m.get("cost_per_flight_rule_usd"))
        if model_cost >= rule_cost:
            reasons.append(f"costs {model_cost} USD, today's rule costs {rule_cost} USD")
    return {"passed": not reasons, "reasons": reasons, "rules": g}


def run(name: str, scenario: str, promote: bool, approver: str = "") -> dict[str, Any]:
    import joblib

    s = settings()
    trainer = {"delay": train_delay, "noshow": train_noshow}[name]
    started = time.time()
    model, metrics, prof, data_sha, params = trainer(s.lake_dir, scenario)
    result = gate(name, metrics)
    os.makedirs(os.path.join(s.models_dir, name), exist_ok=True)
    artefact = os.path.join(s.models_dir, name, f"{name}-{int(started)}.joblib")
    joblib.dump(model, artefact)
    reg = Registry(s.models_dir)
    version = reg.register(name, artefact, metrics, result, data_sha, prof, params)
    print(f"{name} v{version['version']}: {metrics}")
    print(f"  gate: {'PASS' if result['passed'] else 'FAIL ' + '; '.join(result['reasons'])}")
    if promote and result["passed"]:
        stage = "production" if version["risk_tier"] > 2 or approver else "staging"
        reg.promote(name, version["version"], stage, approved_by=approver)
        print(f"  promoted to {stage}")
    return version


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--model", choices=["delay", "noshow", "all"], default="all")
    parser.add_argument("--scenario", default="baseline", help="which lake file to train on")
    parser.add_argument("--promote", action="store_true", help="promote if the gate passes")
    parser.add_argument("--approved-by", default="", help="approver name for Tier 1 and 2 models")
    args = parser.parse_args()
    names = ["delay", "noshow"] if args.model == "all" else [args.model]
    failed = [n for n in names if not run(n, args.scenario, args.promote, args.approved_by)["gate"]["passed"]]
    raise SystemExit(1 if failed else 0)


if __name__ == "__main__":
    main()
