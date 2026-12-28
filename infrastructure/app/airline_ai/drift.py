"""The drift monitor: data drift (PSI per feature), prediction drift and KPI drift.

It compares new data with the training profile stored in the registry for the production model.
Rule of thumb for PSI (population stability index): below 0.1 stable, 0.1 to 0.2 watch,
above 0.2 act (retrain, or find out what changed in the world first).

KPI drift is the one the business feels: the model said 20% of flights would run late, and 12% did.

Run:  python -m airline_ai.drift --model delay --scenario new-runway
Exit code 2 means "act": the MLOps pipeline uses it to open a retraining run.
"""

from __future__ import annotations

import argparse
import math
from typing import Any, Sequence

from .config import lake_path, settings
from .features import BOOKING_FEATURES, FLIGHT_FEATURES, vector
from .registry import Registry
from .train import read_csv

PSI_WATCH, PSI_ACT = 0.1, 0.2
KPI_GAP_ACT = 0.25  # act when the actual rate is more than 25% away from the predicted rate

# segment: a column to check KPI drift on separately, because a change on one kind of route can
# hide inside the average of all routes.
MODELS = {
    "delay": {"file": "flights", "features": FLIGHT_FEATURES, "label": "delayed_15", "segment": "atc_restriction"},
    "noshow": {"file": "bookings", "features": BOOKING_FEATURES, "label": "no_show", "segment": "leisure_route"},
}


def psi_flag(value: float) -> str:
    if value > PSI_ACT:
        return "ACT"
    return "watch" if value > PSI_WATCH else ""


def kpi(rows: list[dict[str, str]], predicted: list[float], label: str) -> dict[str, float]:
    actual = sum(int(r[label]) for r in rows) / len(rows)
    mean_pred = sum(predicted) / len(predicted)
    return {
        "rows": len(rows),
        "predicted_rate": round(mean_pred, 4),
        "actual_rate": round(actual, 4),
        "relative_gap": round((actual - mean_pred) / max(mean_pred, 0.01), 3),
    }


def psi(reference: dict[str, Any], values: Sequence[float]) -> float:
    edges, ref_shares = reference["edges"], reference["shares"]
    counts = [0] * (len(edges) + 1)
    for v in values:
        counts[sum(v > e for e in edges)] += 1
    total = max(1, len(values))
    score = 0.0
    for ref, count in zip(ref_shares, counts):
        new = count / total
        ref, new = max(ref, 1e-4), max(new, 1e-4)  # avoid log(0) on empty bins
        score += (new - ref) * math.log(new / ref)
    return score


def check(name: str, rows: list[dict[str, str]], registry: Registry) -> dict[str, Any]:
    model, version = registry.load(name)
    spec = MODELS[name]
    x = [vector(r, spec["features"]) for r in rows]
    features = {
        f: round(psi(version["profile"][f], [row[j] for row in x]), 4) for j, f in enumerate(spec["features"])
    }
    predicted = [float(v) for v in model.predict_proba(x)[:, 1]]
    report: dict[str, Any] = {
        "model": name,
        "version": version["version"],
        "rows": len(rows),
        "feature_psi": features,
        "mean_prediction": round(sum(predicted) / len(predicted), 4),
    }
    gaps: list[float] = []
    if rows and spec["label"] in rows[0]:
        report["kpi"] = {"all": kpi(rows, predicted, spec["label"])}
        for value in sorted({r[spec["segment"]] for r in rows}):
            idx = [i for i, r in enumerate(rows) if r[spec["segment"]] == value]
            report["kpi"][f"{spec['segment']}={value}"] = kpi([rows[i] for i in idx], [predicted[i] for i in idx], spec["label"])
        gaps = [abs(k["relative_gap"]) for k in report["kpi"].values() if k["rows"] >= 200]
    worst = max(features.values())
    act = worst > PSI_ACT or any(g > KPI_GAP_ACT for g in gaps)
    report["status"] = "act" if act else (psi_flag(worst) or "stable")
    report["drifted_features"] = [f for f, v in features.items() if v > PSI_WATCH]
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--model", choices=list(MODELS), default="delay")
    parser.add_argument("--scenario", default="new-runway", help="which lake file plays 'recent data'")
    parser.add_argument("--last", type=int, default=1500, help="how many of the most recent rows to check")
    args = parser.parse_args()
    s = settings()
    path = lake_path(s.lake_dir, MODELS[args.model]["file"], args.scenario)
    _, rows = read_csv(path)
    report = check(args.model, rows[-args.last:], Registry(s.models_dir))
    print(f"{report['model']} v{report['version']} on the last {report['rows']} rows of {args.scenario}:")
    for f, v in sorted(report["feature_psi"].items(), key=lambda kv: -kv[1]):
        print(f"  PSI {v:6.3f}  {f:24} {psi_flag(v)}")
    for segment, k in report.get("kpi", {}).items():
        flag = "ACT" if k["rows"] >= 200 and abs(k["relative_gap"]) > KPI_GAP_ACT else ""
        print(f"  KPI {segment:18} predicted {k['predicted_rate']:.3f}  actual {k['actual_rate']:.3f}"
              f"  gap {k['relative_gap']:+.0%} on {k['rows']} rows {flag}")
    print(f"status: {report['status'].upper()}")
    raise SystemExit(2 if report["status"] == "act" else 0)


if __name__ == "__main__":
    main()
