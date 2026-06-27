"""Traffic data facade — delegates to pattern-based generation."""

from utils.traffic_patterns import TrafficPattern, generate_traffic_data as _generate

__all__ = ["generate_traffic_data", "TrafficPattern"]


def generate_traffic_data(pattern=None, auto_time: bool = True):
    return _generate(pattern=pattern, auto_time=auto_time)
