"""Publish flight events to the stream, the way movement messages would arrive in real life.

Reads the upcoming schedule from the lake and sends one event per flight. --disrupt makes the
inbound aircraft late on a few flights, so the delay service and the optimiser have work to do.
--bad adds one broken event, to show the dead-letter stream.

Run:  python -m airline_ai.replay --disrupt 6
"""

from __future__ import annotations

import argparse
import json
import os
import random

from .config import settings
from .store import redis_client
from .train import read_csv

STREAM = "flight-events"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--disrupt", type=int, default=0, help="make the inbound aircraft late on N flights")
    parser.add_argument("--bad", action="store_true", help="also send one invalid event")
    args = parser.parse_args()
    s = settings()
    if not s.redis_url:
        raise SystemExit("REDIS_URL is not set: run this inside the platform (docker compose run --rm replay)")
    r = redis_client(s.redis_url)
    _, rows = read_csv(os.path.join(s.lake_dir, "schedule", "upcoming.csv"))
    rng = random.Random(11)
    late = set(rng.sample(range(len(rows)), min(args.disrupt, len(rows))))
    for i, row in enumerate(rows):
        event = dict(row)
        if i in late:  # a late inbound aircraft and a flow restriction: the classic bad morning
            event["inbound_delay_min"] = str(rng.choice([55, 70, 95, 120]))
            event["atc_restriction"] = "1"
            event["weather_score"] = str(round(rng.uniform(0.5, 0.9), 3))
        r.xadd(STREAM, {"data": json.dumps(event)}, maxlen=100000)
    if args.bad:
        r.xadd(STREAM, {"data": json.dumps({"flight_id": "XX999", "inbound_delay_min": "-40"})}, maxlen=100000)
    print(f"sent {len(rows)} flight events ({len(late)} disrupted{', plus 1 invalid' if args.bad else ''}) to {STREAM}")


if __name__ == "__main__":
    main()
