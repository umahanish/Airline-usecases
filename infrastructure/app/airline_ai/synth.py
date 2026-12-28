"""Synthetic airline data for the labs: flights, bookings, the upcoming schedule and spare aircraft.

Everything is made up. Airports are HUB and D01 to D24, flights are XX100 and up, and the numbers
are shaped to teach (a late inbound aircraft makes a late departure), not taken from any airline.

Scenarios change the world the way real life does, so the drift lab has something to find:
- baseline:       the world the models are trained on
- new-runway:     a new runway at the hub: taxi-out times fall and fewer flights run late
- new-competitor: a low-cost rival on leisure routes: more saver fares and more no-shows

Run:  python -m airline_ai.synth --scenario baseline
"""

from __future__ import annotations

import argparse
import csv
import math
import os
import random
from typing import Any

from .config import settings
from .features import BOOKING_FEATURES, FLIGHT_FEATURES

SCENARIOS = ("baseline", "new-runway", "new-competitor")
DESTINATIONS = [f"D{i:02d}" for i in range(1, 25)]
LEISURE = set(DESTINATIONS[::3])  # every third destination is a leisure route


def _sigmoid(x: float) -> float:
    return 1.0 / (1.0 + math.exp(-x))


def flight_row(rng: random.Random, scenario: str, i: int) -> dict[str, Any]:
    dest = rng.choice(DESTINATIONS)
    hour = rng.choice(range(0, 24))
    inbound_delay = max(0.0, rng.gauss(4, 14)) if rng.random() < 0.55 else 0.0
    buffer = rng.choice([20, 30, 40, 50, 60, 75, 90])
    weather = min(1.0, max(0.0, rng.betavariate(1.5, 6)))
    atc = 1 if rng.random() < (0.10 + 0.25 * weather) else 0
    load = min(1.0, max(0.3, rng.gauss(0.82, 0.1)))
    taxi_out = max(6.0, rng.gauss(18, 5))
    if scenario == "new-runway":
        taxi_out = max(5.0, taxi_out - 8.0)
    distance = rng.choice([450, 900, 1400, 2200, 3500, 5200, 7000])
    # The hidden rule behind the label. The model has to learn it from the columns.
    score = (
        -3.4
        + 0.13 * max(0.0, inbound_delay - buffer + 30)
        + 4.8 * weather
        + 2.2 * atc
        + 2.0 * (load - 0.8)
        + 0.12 * (taxi_out - 18)
        + (1.0 if 17 <= hour <= 22 else 0.0)
        + rng.gauss(0, 0.3)
    )
    return {
        "flight_id": f"XX{100 + i}",
        "origin": "HUB",
        "destination": dest,
        "departure_hour": hour,
        "day_of_week": rng.randrange(7),
        "inbound_delay_min": round(inbound_delay, 1),
        "turnaround_buffer_min": buffer,
        "weather_score": round(weather, 3),
        "atc_restriction": atc,
        "load_factor": round(load, 3),
        "taxi_out_min": round(taxi_out, 1),
        "distance_km": distance,
        "delayed_15": 1 if _sigmoid(score) > rng.random() else 0,
    }


def booking_row(rng: random.Random, scenario: str, i: int, flight: dict[str, Any]) -> dict[str, Any]:
    leisure = flight["destination"] in LEISURE
    saver_share = 0.45 + (0.3 if scenario == "new-competitor" and leisure else 0.0)
    fare_class = 2 if rng.random() < saver_share else (0 if rng.random() < 0.3 else 1)
    days_ahead = int(min(330, max(0, rng.expovariate(1 / 35))))
    connecting = 1 if rng.random() < 0.55 else 0
    tier = rng.choices([0, 1, 2, 3], weights=[55, 25, 14, 6])[0]
    checked_in = 1 if rng.random() < 0.6 else 0
    group = rng.choices([1, 2, 3, 4, 6], weights=[60, 25, 7, 6, 2])[0]
    score = (
        -2.6
        + 0.9 * (fare_class == 0)        # flexible tickets can be changed for free
        - 0.4 * (fare_class == 2)
        + 0.006 * days_ahead
        + 0.5 * connecting
        - 0.35 * tier
        - 1.8 * checked_in
        - 0.15 * (group - 1)
        + (1.2 if scenario == "new-competitor" and leisure else 0.0)
        + rng.gauss(0, 0.5)
    )
    return {
        "booking_id": f"B{i:06d}",
        "flight_id": flight["flight_id"],
        "fare_class": fare_class,
        "days_booked_ahead": days_ahead,
        "is_connecting": connecting,
        "loyalty_tier": tier,
        "checked_in": checked_in,
        "group_size": group,
        "leisure_route": 1 if leisure else 0,
        "no_show": 1 if _sigmoid(score) > rng.random() else 0,
    }


def tails(rng: random.Random) -> list[dict[str, Any]]:
    """Spare aircraft at the hub: the recovery optimiser assigns them to late flights."""
    rows = []
    for i in range(8):
        rows.append({
            "tail": f"SPARE-{i + 1:02d}",
            "aircraft_type": rng.choice(["narrow", "narrow", "wide"]),
            "ready_in_min": rng.choice([0, 15, 30, 45, 60, 90]),
            "seats": 0,
        })
        rows[-1]["seats"] = 180 if rows[-1]["aircraft_type"] == "narrow" else 320
    return rows


def write_csv(path: str, rows: list[dict[str, Any]]) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def generate(lake_dir: str, scenario: str = "baseline", flights: int = 6000, seed: int = 7) -> dict[str, str]:
    if scenario not in SCENARIOS:
        raise ValueError(f"scenario must be one of {SCENARIOS}")
    rng = random.Random(f"{seed}-{scenario}")
    flight_rows = [flight_row(rng, scenario, i) for i in range(flights)]
    bookings: list[dict[str, Any]] = []
    for f in flight_rows[: flights // 3]:  # bookings for a third of the flights keep the file small
        for _ in range(rng.randint(12, 30)):
            bookings.append(booking_row(rng, scenario, len(bookings), f))
    upcoming = flight_rows[-40:]  # the last 40 flights play "the next few hours" for the services
    paths = {
        "flights": os.path.join(lake_dir, "flights", f"{scenario}.csv"),
        "bookings": os.path.join(lake_dir, "bookings", f"{scenario}.csv"),
        "upcoming": os.path.join(lake_dir, "schedule", "upcoming.csv"),
        "tails": os.path.join(lake_dir, "fleet", "tails.csv"),
        "upcoming_bookings": os.path.join(lake_dir, "bookings", "upcoming.csv"),
    }
    write_csv(paths["flights"], flight_rows)
    write_csv(paths["bookings"], bookings)
    if scenario == "baseline":
        write_csv(paths["upcoming"], [{k: v for k, v in f.items() if k != "delayed_15"} for f in upcoming])
        write_csv(paths["tails"], tails(rng))
        future = []  # bookings on the upcoming flights: what the no-show batch job forecasts
        for f in upcoming:
            for _ in range(rng.randint(140, 175) if int(f["distance_km"]) < 4000 else rng.randint(250, 300)):
                b = booking_row(rng, scenario, 900000 + len(future), f)
                b.pop("no_show")
                future.append(b)
        write_csv(paths["upcoming_bookings"], future)
    else:  # the schedule, the fleet and future bookings come from the baseline run only
        del paths["upcoming"], paths["tails"], paths["upcoming_bookings"]
    # The column contract is checked here, so a change to features.py shows up at once.
    missing = [c for c in FLIGHT_FEATURES if c not in flight_rows[0]] + [c for c in BOOKING_FEATURES if c not in bookings[0]]
    if missing:
        raise RuntimeError(f"synthetic data lacks feature columns: {missing}")
    return paths


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--scenario", choices=SCENARIOS, default="baseline")
    parser.add_argument("--flights", type=int, default=6000)
    args = parser.parse_args()
    paths = generate(settings().lake_dir, args.scenario, args.flights)
    for name, path in paths.items():
        print(f"wrote {name:9} {path}")


if __name__ == "__main__":
    main()
