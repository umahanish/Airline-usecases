"""Disruption recovery: which spare aircraft should take which late flight? An optimisation service.

It is operations research, not machine learning: an assignment problem solved exactly with the
Hungarian algorithm (scipy's linear_sum_assignment). The delay model says which flights are at risk;
this service proposes the swaps that save the most passenger delay for their cost.

  delay-service /flights ──► late flights ──┐
  lake/fleet/tails.csv  ──► spare aircraft ─┴─► cost matrix ──► assignment ──► PROPOSAL for the controller

It proposes and never executes: an operations controller approves each swap, and the crew system
checks crew legality before anything changes. If this service also assigned crew, it would be
worker task allocation, a high-risk area under the EU AI Act, and the use case would move to Tier 2.

All money figures are ILLUSTRATIVE.

HTTP on port 8082:
  GET  /health
  POST /plan         {"flights": [...], "tails": [...]} -> the best swaps (both lists optional)
  GET  /plan/auto    plan for the flights the delay service flags now, with the spare aircraft in the lake
"""

from __future__ import annotations

import os
from typing import Any

from .config import lake_path, settings
from .train import read_csv
from .web import Router, call, log, serve

COST_PER_PASSENGER_MINUTE = 1.5   # ILLUSTRATIVE: compensation, missed connections, goodwill
SWAP_COST = 4000.0                # ILLUSTRATIVE: repositioning, catering and crew paperwork per swap
TYPICAL_DELAY_IF_FLAGGED = 45.0   # minutes added to the knock-on delay when the model flags a flight
NO_SWAP = 10**9                   # cost of an impossible pairing


def expected_delay_min(flight: dict[str, Any]) -> float:
    """Knock-on delay from the late inbound aircraft, plus the model's risk times a typical delay."""
    knock_on = max(0.0, float(flight.get("inbound_delay_min", 0)) - float(flight.get("turnaround_buffer_min", 0)))
    return knock_on + float(flight.get("p_delay_15", 0)) * TYPICAL_DELAY_IF_FLAGGED


def needs(flight: dict[str, Any]) -> str:
    return "wide" if float(flight.get("distance_km", 0)) > 4000 else "narrow"


def passengers(flight: dict[str, Any]) -> float:
    seats = 320 if needs(flight) == "wide" else 180
    return float(flight.get("passengers", float(flight.get("load_factor", 0.8)) * seats))


def cost_matrix(flights: list[dict[str, Any]], tails: list[dict[str, Any]]) -> list[list[float]]:
    """One row per flight. Columns: each spare aircraft, then one "keep your own aircraft" column per flight."""
    n_f, n_t = len(flights), len(tails)
    cost = [[float(NO_SWAP)] * (n_t + n_f) for _ in range(n_f)]
    for i, f in enumerate(flights):
        pax = passengers(f)
        cost[i][n_t + i] = expected_delay_min(f) * pax * COST_PER_PASSENGER_MINUTE  # keep the planned aircraft
        for j, t in enumerate(tails):
            if t["aircraft_type"] == needs(f) and float(t["seats"]) >= pax:
                cost[i][j] = float(t["ready_in_min"]) * pax * COST_PER_PASSENGER_MINUTE + SWAP_COST
    return cost


def plan(flights: list[dict[str, Any]], tails: list[dict[str, Any]]) -> dict[str, Any]:
    from scipy.optimize import linear_sum_assignment

    if not flights:
        return {"swaps": [], "kept": [], "saving_usd": 0, "status": "nothing to plan"}
    n_t = len(tails)
    cost = cost_matrix(flights, tails)
    rows, cols = linear_sum_assignment(cost)
    swaps, kept = [], []
    for i, j in zip(rows, cols):
        f = flights[i]
        if j >= n_t:
            kept.append(f["flight_id"])
            continue
        swaps.append({
            "flight_id": f["flight_id"],
            "spare_tail": tails[j]["tail"],
            "expected_delay_min_now": round(expected_delay_min(f)),
            "expected_delay_min_with_swap": int(float(tails[j]["ready_in_min"])),
            "saving_usd": round(cost[i][n_t + i] - cost[i][j]),
        })
    return {
        "status": "proposal: an operations controller approves each swap; crew legality is checked by the crew system",
        "swaps": sorted(swaps, key=lambda s: -s["saving_usd"]),
        "kept": kept,
        "saving_usd": sum(s["saving_usd"] for s in swaps),
        "money_is_illustrative": True,
    }


def build_router(s: Any) -> Router:
    r = Router()
    fleet_path = lake_path(s.lake_dir, "fleet", "tails")

    def spare_tails() -> list[dict[str, Any]]:
        return read_csv(fleet_path)[1] if os.path.exists(fleet_path) else []

    @r.get("/health")
    def health(_: dict[str, Any], __: dict[str, str]) -> tuple[int, Any]:
        return 200, {"status": "ok", "spare_tails": len(spare_tails())}

    @r.post("/plan")
    def plan_route(body: dict[str, Any], _: dict[str, str]) -> tuple[int, Any]:
        return 200, plan(body.get("flights", []), body.get("tails") or spare_tails())

    @r.get("/plan/auto")
    def auto(_: dict[str, Any], __: dict[str, str]) -> tuple[int, Any]:
        flagged = [f for f in call("GET", f"{s.delay_url}/flights")["flights"] if f["alert"]]
        flights = []
        for f in flagged[:10]:
            detail = call("GET", f"{s.delay_url}/flights/{f['flight_id']}")
            flights.append({"flight_id": f["flight_id"], "p_delay_15": f["p_delay_15"], **(detail.get("features") or {})})
        result = plan(flights, spare_tails())
        log("recovery_plan", flagged=len(flagged), swaps=len(result["swaps"]), saving_usd=result["saving_usd"])
        return 200, {"flagged_flights": len(flagged), **result}

    return r


def main() -> None:
    s = settings()
    serve(build_router(s), int(os.getenv("PORT", "8082")), "recovery-optimiser")


if __name__ == "__main__":
    main()
