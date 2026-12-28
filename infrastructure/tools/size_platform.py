"""Size the platform for a typical hub carrier, from business volumes to pods, tokens and money.

Every input is an ILLUSTRATIVE assumption for practice, not a benchmark: change them with
--departures, --conversations and the other options, and defend your numbers in the drill.
Model prices are Anthropic's first-party list prices per million tokens (Claude Haiku 5.5 $0.10 in,
$0.50 out; Claude Opus 5.6 $4 in, $20 out). Bedrock and Vertex AI set their own prices: check them.

Run:  python tools/size_platform.py --departures 600 --conversations 50000
"""

from __future__ import annotations

import argparse
import math

PRICES = {"small": (0.10, 0.50), "large": (4.00, 20.00)}  # USD per million tokens (in, out)


def size(a: argparse.Namespace) -> list[tuple[str, str, str]]:
    rows: list[tuple[str, str, str]] = []
    # Delay prediction: movement and status messages per flight, scored as they arrive.
    events_day = a.departures * a.events_per_flight
    peak_eps = events_day / 86400 * a.peak_factor
    scorer_pods = max(2, math.ceil(peak_eps / a.scores_per_pod_s))
    rows += [
        ("Delay events per day", f"{events_day:,.0f}", f"{a.departures} departures x {a.events_per_flight} messages"),
        ("Delay events per second at peak", f"{peak_eps:,.1f}", f"x{a.peak_factor} the daily average"),
        ("delay-service pods", str(scorer_pods), f"{a.scores_per_pod_s} scores/s per pod, at least 2 for availability"),
    ]
    # No-show: every open booking on the next 72 hours of flights, scored each hour.
    bookings = a.departures * 3 * a.seats * a.load
    rows.append(("Bookings scored per hourly run", f"{bookings:,.0f}", "next 72 hours of departures"))
    # Virtual agent: turns and gateway calls.
    turns_day = a.conversations * a.turns
    small_calls = turns_day * a.small_per_turn
    large_calls = turns_day * a.large_per_turn
    peak_calls_s = (small_calls + large_calls) / 86400 * a.peak_factor
    agent_pods = max(2, math.ceil(turns_day / 86400 * a.peak_factor / a.turns_per_pod_s))
    rows += [
        ("Agent turns per day", f"{turns_day:,.0f}", f"{a.conversations:,} conversations x {a.turns} turns"),
        ("Gateway calls per second at peak", f"{peak_calls_s:,.1f}", "check this against your model quota"),
        ("virtual-agent pods", str(agent_pods), f"{a.turns_per_pod_s} turns/s per pod; most time is spent waiting on the model"),
    ]
    tok_small = small_calls * (a.small_in + a.small_out)
    tok_large = large_calls * (a.large_in + a.large_out)
    cost_small = small_calls * (a.small_in * PRICES["small"][0] + a.small_out * PRICES["small"][1]) / 1e6
    cost_large = large_calls * (a.large_in * PRICES["large"][0] + a.large_out * PRICES["large"][1]) / 1e6
    cached = cost_large * a.cache_hit  # gateway cache hits cost nothing
    month = (cost_small + cost_large - cached) * 30
    rows += [
        ("Tokens per day, small tier", f"{tok_small / 1e6:,.1f} M", f"{a.small_in} in + {a.small_out} out per call"),
        ("Tokens per day, large tier", f"{tok_large / 1e6:,.1f} M", f"{a.large_in} in + {a.large_out} out per call"),
        ("Model cost per month (USD)", f"{month:,.0f}", f"after a {a.cache_hit:.0%} gateway cache hit rate on the large tier"),
        ("Model cost per conversation (USD)", f"{month / 30 / a.conversations:.4f}", "the number finance will ask for"),
        ("Share of model cost from the large tier", f"{(cost_large - cached) / (cost_small + cost_large - cached):.0%}",
         "routing to the small tier is the first lever"),
    ]
    return rows


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--departures", type=int, default=600, help="departures per day (ILLUSTRATIVE)")
    p.add_argument("--events-per-flight", type=int, default=40)
    p.add_argument("--seats", type=int, default=250)
    p.add_argument("--load", type=float, default=0.8)
    p.add_argument("--conversations", type=int, default=50000, help="virtual agent conversations per day")
    p.add_argument("--turns", type=float, default=4)
    p.add_argument("--small-per-turn", type=float, default=1.3, help="intent, plus triage and summary on claims")
    p.add_argument("--large-per-turn", type=float, default=0.35, help="policy answers")
    p.add_argument("--small-in", type=int, default=250)
    p.add_argument("--small-out", type=int, default=10)
    p.add_argument("--large-in", type=int, default=1200)
    p.add_argument("--large-out", type=int, default=150)
    p.add_argument("--cache-hit", type=float, default=0.15)
    p.add_argument("--peak-factor", type=float, default=4.0, help="peak hour over the daily average (disruption days)")
    p.add_argument("--scores-per-pod-s", type=float, default=200)
    p.add_argument("--turns-per-pod-s", type=float, default=5)
    rows = size(p.parse_args())
    width = max(len(r[0]) for r in rows)
    print("ILLUSTRATIVE sizing: every input is an assumption to defend, not a benchmark.\n")
    for name, value, note in rows:
        print(f"{name:<{width}}  {value:>12}   {note}")


if __name__ == "__main__":
    main()
