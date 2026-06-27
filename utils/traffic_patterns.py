"""Realistic traffic generation — time-of-day and weather patterns."""

import random
from datetime import datetime
from enum import Enum


class TrafficPattern(str, Enum):
    NORMAL = "Normal"
    MORNING_PEAK = "Morning Peak"
    OFFICE = "Office Hours"
    NIGHT = "Night"
    RAIN = "Rain"


def _clamp(value: int, low: int = 5, high: int = 120) -> int:
    return max(low, min(high, value))


def _vary(base: int, spread: int) -> int:
    return _clamp(base + random.randint(-spread, spread))


def _pattern_ranges(pattern: TrafficPattern) -> dict[str, tuple[int, int]]:
    """Per-lane (min, max) bias ranges for each direction."""
    if pattern == TrafficPattern.MORNING_PEAK:
        return {
            "North": (55, 95),
            "South": (15, 45),
            "East": (40, 80),
            "West": (35, 70),
        }
    if pattern == TrafficPattern.OFFICE:
        return {
            "North": (35, 75),
            "South": (35, 75),
            "East": (50, 90),
            "West": (50, 90),
        }
    if pattern == TrafficPattern.NIGHT:
        return {
            "North": (5, 25),
            "South": (5, 25),
            "East": (8, 30),
            "West": (8, 30),
        }
    if pattern == TrafficPattern.RAIN:
        return {
            "North": (45, 85),
            "South": (45, 85),
            "East": (45, 85),
            "West": (45, 85),
        }
    return {
        "North": (20, 70),
        "South": (20, 70),
        "East": (20, 70),
        "West": (20, 70),
    }


def infer_pattern_from_clock() -> TrafficPattern:
    hour = datetime.now().hour
    if 7 <= hour < 10:
        return TrafficPattern.MORNING_PEAK
    if 10 <= hour < 17:
        return TrafficPattern.OFFICE
    if hour >= 22 or hour < 5:
        return TrafficPattern.NIGHT
    return TrafficPattern.NORMAL


def generate_traffic_data(
    pattern: TrafficPattern | None = None,
    *,
    auto_time: bool = False,
) -> dict[str, int]:
    """
    Generate lane counts using realistic patterns instead of uniform random.

    If pattern is None and auto_time is True, picks pattern from system clock.
    """
    if pattern is None:
        pattern = infer_pattern_from_clock() if auto_time else TrafficPattern.NORMAL

    ranges = _pattern_ranges(pattern)
    data = {
        lane: random.randint(lo, hi)
        for lane, (lo, hi) in ranges.items()
    }

    if pattern == TrafficPattern.RAIN:
        for lane in data:
            data[lane] = _vary(int(data[lane] * 1.15), 8)

    if pattern == TrafficPattern.MORNING_PEAK:
        data["North"] = _vary(data["North"], 5)
        data["South"] = _vary(max(data["South"] - 10, 10), 3)

    return data


def pattern_description(pattern: TrafficPattern) -> str:
    descriptions = {
        TrafficPattern.NORMAL: "Balanced suburban flow across all approaches.",
        TrafficPattern.MORNING_PEAK: "Heavy inbound commute on North; lighter reverse flow.",
        TrafficPattern.OFFICE: "Bidirectional office district — elevated East/West corridors.",
        TrafficPattern.NIGHT: "Low overnight volume with sparse platooning.",
        TrafficPattern.RAIN: "Reduced speeds — higher queue buildup on all approaches.",
    }
    return descriptions.get(pattern, "")
