"""Adaptive signal timing — green duration from queue pressure and wait times."""

from core.config import DEFAULT_GREEN_TIME, MAX_GREEN_TIME, MIN_GREEN_TIME


def axis_queues(stats: dict) -> tuple[int, int, float, float]:
    """Return NS queue, EW queue, NS max wait, EW max wait."""
    ns_q = stats["North"]["count"] + stats["South"]["count"]
    ew_q = stats["East"]["count"] + stats["West"]["count"]
    ns_wait = max(stats["North"]["max_wait"], stats["South"]["max_wait"])
    ew_wait = max(stats["East"]["max_wait"], stats["West"]["max_wait"])
    return ns_q, ew_q, ns_wait, ew_wait


def calculate_green_duration(
    axis: str,
    lane_stats: dict,
    *,
    speed_factor: float = 1.0,
) -> int:
    """
    Compute adaptive green seconds for NS or EW axis.

    Factors: relative queue depth, max waiting time, scenario speed.
    """
    ns_q, ew_q, ns_wait, ew_wait = axis_queues(lane_stats)

    if axis == "NS":
        own_q, other_q, own_wait = ns_q, ew_q, ns_wait
    else:
        own_q, other_q, own_wait = ew_q, ns_q, ew_wait

    total = max(ns_q + ew_q, 1)
    queue_ratio = own_q / total
    base = DEFAULT_GREEN_TIME

    if queue_ratio > 0.65 and own_q > other_q + 2:
        base += 8
    elif queue_ratio > 0.55:
        base += 4
    elif own_q < other_q - 3:
        base -= 3

    if own_wait > 25:
        base += 6
    elif own_wait > 15:
        base += 3

    duration = int(base / max(speed_factor, 0.5))
    return max(MIN_GREEN_TIME, min(MAX_GREEN_TIME, duration))


def congestion_level(total_vehicles: int) -> str:
    from core.config import CONGESTION_CRITICAL, CONGESTION_WARNING

    if total_vehicles >= CONGESTION_CRITICAL:
        return "Critical"
    if total_vehicles >= CONGESTION_WARNING:
        return "Moderate"
    return "Normal"
