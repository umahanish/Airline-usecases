"""The feature contract: one definition of each feature, used by training and by live scoring.

This is the job a feature store does for the platform: "minutes late inbound" is computed one way, in
one place, and both the training job and the live delay service read it from here. Change a feature
and you bump FEATURE_SET_VERSION; the registry refuses a model trained on another version.
"""

from __future__ import annotations

from typing import Any, Mapping, Sequence

FEATURE_SET_VERSION = "flight-v1+booking-v1"

FLIGHT_FEATURES: tuple[str, ...] = (
    "inbound_delay_min",      # minutes late of the inbound aircraft (from movement messages)
    "turnaround_buffer_min",  # scheduled ground time minus the minimum turnaround
    "departure_hour",
    "day_of_week",
    "weather_score",          # 0 calm to 1 severe, origin and destination combined
    "atc_restriction",        # 1 if an air traffic flow restriction is active
    "load_factor",
    "taxi_out_min",           # expected taxi-out at the hub
    "distance_km",
)

BOOKING_FEATURES: tuple[str, ...] = (
    "fare_class",             # 0 flexible, 1 standard, 2 saver
    "days_booked_ahead",
    "is_connecting",
    "loyalty_tier",           # 0 none to 3 top tier
    "checked_in",             # checked in by 24 hours before departure
    "group_size",
    "leisure_route",
)

# Allowed ranges. Live events outside them are rejected before scoring (a cheap data quality gate).
RANGES: dict[str, tuple[float, float]] = {
    "inbound_delay_min": (0, 1440),
    "turnaround_buffer_min": (0, 600),
    "departure_hour": (0, 23),
    "day_of_week": (0, 6),
    "weather_score": (0, 1),
    "atc_restriction": (0, 1),
    "load_factor": (0, 1),
    "taxi_out_min": (0, 120),
    "distance_km": (50, 20000),
    "fare_class": (0, 2),
    "days_booked_ahead": (0, 365),
    "is_connecting": (0, 1),
    "loyalty_tier": (0, 3),
    "checked_in": (0, 1),
    "group_size": (1, 9),
    "leisure_route": (0, 1),
}


def vector(row: Mapping[str, Any], names: Sequence[str]) -> list[float]:
    """The model input for one row, in the contract's order. Raises ValueError on a bad value."""
    out: list[float] = []
    for name in names:
        if name not in row or row[name] in ("", None):
            raise ValueError(f"missing feature {name}")
        value = float(row[name])
        low, high = RANGES[name]
        if not low <= value <= high:
            raise ValueError(f"feature {name}={value} is outside {low}..{high}")
        out.append(value)
    return out


def check_columns(header: Sequence[str], names: Sequence[str]) -> None:
    missing = [n for n in names if n not in header]
    if missing:
        raise ValueError(f"dataset lacks feature columns {missing}")
