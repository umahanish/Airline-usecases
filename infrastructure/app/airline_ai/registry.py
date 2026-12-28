"""A file-based model registry: versions, stages, metrics, lineage and promotion rules.

It does on a laptop what SageMaker Model Registry, the Azure ML registry, Vertex AI Model Registry
or MLflow do in the cloud: every model version records the data it was trained on, the feature set,
its evaluation, and its stage. Services load the version in "production" and nothing else.

Promotion rules follow the platform's risk tiers (docs/14 in this repo):
- the evaluation gate must pass for any stage;
- Tier 1 and Tier 2 models also need a named approver before production (the model risk review).
"""

from __future__ import annotations

import hashlib
import json
import os
import time
from typing import Any

from .features import FEATURE_SET_VERSION

STAGES = ("candidate", "staging", "production", "archived")

# Which tier each model sits in, from the guide's decision flow (docs/14-shared-data-and-ai-platform.md).
RISK_TIERS = {
    "delay": 4,          # decision support for the operations centre; people decide
    "noshow": 4,         # feeds overbooking and meal counts; revenue rules cap the overbooking
    "claim-triage": 3,   # customer-facing GenAI path
}


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


class Registry:
    def __init__(self, models_dir: str) -> None:
        self.dir = models_dir
        self.path = os.path.join(models_dir, "registry.json")
        os.makedirs(models_dir, exist_ok=True)

    # --- storage -----------------------------------------------------------------------------
    def _read(self) -> dict[str, Any]:
        if not os.path.exists(self.path):
            return {"models": {}}
        with open(self.path, encoding="utf-8") as fh:
            return json.load(fh)

    def _write(self, data: dict[str, Any]) -> None:
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, sort_keys=True)
        try:
            os.replace(tmp, self.path)  # atomic on a disk: a reader never sees half a file
        except OSError:
            # Some bucket mounts (Mountpoint for S3) cannot rename: write in place instead. Only the
            # training job writes the registry, one run at a time (the pipeline's concurrency group).
            with open(self.path, "w", encoding="utf-8") as fh:
                json.dump(data, fh, indent=2, sort_keys=True)
            os.remove(tmp)

    # --- API -----------------------------------------------------------------------------------
    def register(self, name: str, artefact_path: str, metrics: dict[str, float], gate: dict[str, Any],
                 data_sha256: str, profile: dict[str, Any], params: dict[str, Any]) -> dict[str, Any]:
        data = self._read()
        model = data["models"].setdefault(name, {"versions": []})
        version = {
            "version": len(model["versions"]) + 1,
            "artefact": os.path.relpath(artefact_path, self.dir),
            "sha256": sha256_file(artefact_path),
            "feature_set": FEATURE_SET_VERSION,
            "data_sha256": data_sha256,
            "metrics": metrics,
            "gate": gate,
            "params": params,
            "profile": profile,  # training distribution of each feature, for the drift monitor
            "risk_tier": RISK_TIERS.get(name, 4),
            "stage": "candidate",
            "approved_by": "",
            "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        model["versions"].append(version)
        self._write(data)
        return version

    def versions(self, name: str) -> list[dict[str, Any]]:
        return self._read()["models"].get(name, {}).get("versions", [])

    def get(self, name: str, stage: str = "production") -> dict[str, Any] | None:
        for v in reversed(self.versions(name)):
            if v["stage"] == stage:
                return v
        return None

    def promote(self, name: str, version: int, stage: str, approved_by: str = "") -> dict[str, Any]:
        if stage not in STAGES:
            raise ValueError(f"stage must be one of {STAGES}")
        data = self._read()
        versions = data["models"].get(name, {}).get("versions", [])
        target = next((v for v in versions if v["version"] == version), None)
        if target is None:
            raise ValueError(f"{name} has no version {version}")
        if stage in ("staging", "production") and not target["gate"].get("passed"):
            raise ValueError(f"{name} v{version} failed its evaluation gate: {target['gate'].get('reasons')}")
        if target["feature_set"] != FEATURE_SET_VERSION:
            raise ValueError(f"{name} v{version} uses feature set {target['feature_set']}, services use {FEATURE_SET_VERSION}")
        if stage == "production" and target["risk_tier"] <= 2 and not approved_by:
            raise ValueError(f"{name} is Tier {target['risk_tier']}: production needs a named approver (model risk review)")
        if stage == "production":
            for v in versions:  # one production version at a time; the old one stays for rollback
                if v["stage"] == "production" and v is not target:
                    v["stage"] = "archived"
        target["stage"] = stage
        if approved_by:
            target["approved_by"] = approved_by
        self._write(data)
        return target

    def rollback(self, name: str) -> dict[str, Any]:
        """Put the newest archived version that passed its gate back into production."""
        current = self.get(name, "production")
        for v in reversed(self.versions(name)):
            if v["stage"] == "archived" and v["gate"].get("passed") and (current is None or v["version"] != current["version"]):
                return self.promote(name, v["version"], "production", approved_by=v.get("approved_by", ""))
        raise ValueError(f"{name} has no earlier version to roll back to")

    def load(self, name: str, stage: str = "production") -> tuple[Any, dict[str, Any]]:
        """Load the model for a stage, after checking its file has not changed since registration."""
        import joblib  # only services that score need scikit-learn and joblib

        version = self.get(name, stage)
        if version is None:
            raise LookupError(f"no {name} model in {stage}: run the training job (lab 2)")
        path = os.path.join(self.dir, version["artefact"])
        if sha256_file(path) != version["sha256"]:
            raise RuntimeError(f"{name} v{version['version']}: artefact checksum does not match the registry")
        return joblib.load(path), version  # NOSONAR - our own artefact, checksum verified above


def main() -> None:
    """python -m airline_ai.registry list | promote NAME VERSION STAGE [--approved-by WHO] | rollback NAME"""
    import argparse

    from .config import settings

    parser = argparse.ArgumentParser(description="The model registry (lab 2).")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    p = sub.add_parser("promote")
    p.add_argument("name")
    p.add_argument("version", type=int)
    p.add_argument("stage", choices=STAGES)
    p.add_argument("--approved-by", default="")
    r = sub.add_parser("rollback")
    r.add_argument("name")
    args = parser.parse_args()
    reg = Registry(settings().models_dir)
    if args.cmd == "list":
        for name in sorted(reg._read()["models"]):
            for v in reg.versions(name):
                m = v["metrics"]
                money = m.get("cost_per_1000_flights_model_usd", m.get("cost_per_flight_model_usd", "-"))
                print(f"{name:7} v{v['version']:<3} {v['stage']:10} tier {v['risk_tier']}  gate {'PASS' if v['gate'].get('passed') else 'FAIL'}"
                      f"  auc {m.get('auc', '-')}  cost {money}  data {v['data_sha256'][:12]}  {v['created_at']}")
    elif args.cmd == "promote":
        v = reg.promote(args.name, args.version, args.stage, approved_by=args.approved_by)
        print(f"{args.name} v{v['version']} is now in {v['stage']}")
    else:
        v = reg.rollback(args.name)
        print(f"{args.name} rolled back: v{v['version']} is in production")


if __name__ == "__main__":
    main()
