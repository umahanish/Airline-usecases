"""No-show forecasting, as a batch job: one forecast per upcoming flight, for two consumers.

  lake/bookings/upcoming.csv ──► production no-show model ──► expected no-shows per flight
                                                             ├─► revenue management: seats to overbook
                                                             └─► catering: meals to load

One model, two uses: the reuse the first wave is built on (docs/16 in this repo). Revenue rules cap
the overbooking, and a person in revenue management can change it; the model only advises (Tier 4).

Run:  python -m airline_ai.noshow_batch          (Kubernetes runs it as a CronJob)
"""

from __future__ import annotations

import csv
import math
import os
import time
from typing import Any

from .config import lake_path, settings
from .features import BOOKING_FEATURES, vector
from .registry import Registry
from .store import database
from .train import read_csv
from .web import log

MAX_OVERBOOK_SHARE = 0.03   # revenue rule (ILLUSTRATIVE): never overbook more than 3% of bookings
SAFETY_MARGIN = 1.0         # keep one expected no-show in hand, so a bad forecast rarely denies boarding


def forecast(rows: list[dict[str, str]], model: Any) -> dict[str, dict[str, float]]:
    probs = model.predict_proba([vector(r, BOOKING_FEATURES) for r in rows])[:, 1]
    flights: dict[str, dict[str, float]] = {}
    for row, p in zip(rows, probs):
        f = flights.setdefault(row["flight_id"], {"bookings": 0, "expected": 0.0})
        f["bookings"] += 1
        f["expected"] += float(p)
    for f in flights.values():
        cap = math.floor(f["bookings"] * MAX_OVERBOOK_SHARE)
        f["overbook"] = max(0, min(cap, math.floor(f["expected"] - SAFETY_MARGIN)))
        f["meals"] = math.ceil(f["bookings"] - f["expected"])
    return flights


def main() -> None:
    s = settings()
    model, version = Registry(s.models_dir).load("noshow")
    _, rows = read_csv(lake_path(s.lake_dir, "bookings", "upcoming"))
    flights = forecast(rows, model)
    db = database(s.database_url)
    out_path = os.path.join(s.lake_dir, "forecasts", f"noshow-{time.strftime('%Y%m%dT%H%M%S')}.csv")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["flight_id", "bookings", "expected_no_shows", "overbook_seats", "meals_to_load", "model_version"])
        for flight_id, f in sorted(flights.items()):
            row = {
                "flight_id": flight_id,
                "bookings": int(f["bookings"]),
                "expected_no_shows": round(f["expected"], 2),
                "overbook_seats": int(f["overbook"]),
                "meals_to_load": int(f["meals"]),
                "model_version": version["version"],
            }
            writer.writerow(row.values())
            db.insert("noshow_forecast", row)
    total = sum(f["bookings"] for f in flights.values())
    log("noshow_batch", flights=len(flights), bookings=total, model_version=version["version"], output=out_path)
    print(f"forecast {len(flights)} flights ({total} bookings) with no-show model v{version['version']}: {out_path}")


if __name__ == "__main__":
    main()
