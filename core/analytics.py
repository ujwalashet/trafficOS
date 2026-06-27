"""Traffic analytics — rolling metrics for dashboards and monitoring."""

import time
from collections import defaultdict


class AnalyticsEngine:
    def __init__(self, max_history: int = 120):
        self.max_history = max_history
        self.history: list[dict] = []
        self.cycle_count = 0
        self._last_state: str | None = None
        self.green_seconds = 0.0
        self.total_seconds = 0.0
        self.vehicles_served_total = 0
        self._wait_history: list[float] = []
        self.emergency_count = 0

    def record(
        self,
        traffic_data: dict[str, int],
        fsm_state: str,
        *,
        emergency_active: bool = False,
        delta_sec: float = 1.0,
        avg_wait: float = 0.0,
        vehicles_served: int = 0,
    ):
        total = sum(traffic_data.values())

        if self._last_state and self._last_state != fsm_state:
            self.cycle_count += 1

        self._last_state = fsm_state
        self.total_seconds += delta_sec
        self.vehicles_served_total = vehicles_served

        if "GREEN" in fsm_state and fsm_state != "EMERGENCY_OVERRIDE":
            self.green_seconds += delta_sec

        if emergency_active:
            self.emergency_count += 1

        if avg_wait > 0:
            self._wait_history.append(avg_wait)
            if len(self._wait_history) > self.max_history:
                self._wait_history.pop(0)

        entry = {
            "timestamp": time.time(),
            "North": traffic_data["North"],
            "South": traffic_data["South"],
            "East": traffic_data["East"],
            "West": traffic_data["West"],
            "total": total,
            "state": fsm_state,
            "emergency": emergency_active,
            "avg_wait": avg_wait,
        }
        self.history.append(entry)
        if len(self.history) > self.max_history:
            self.history.pop(0)

    def congestion_series(self) -> tuple[list[int], list[int]]:
        totals = [h["total"] for h in self.history]
        return list(range(len(totals))), totals

    def wait_time_series(self) -> tuple[list[int], list[float]]:
        waits = [h.get("avg_wait", 0) for h in self.history]
        return list(range(len(waits))), waits

    def lane_throughput(self) -> dict[str, float]:
        if not self.history:
            return {lane: 0.0 for lane in ("North", "South", "East", "West")}
        sums = defaultdict(float)
        for h in self.history:
            for lane in ("North", "South", "East", "West"):
                sums[lane] += h[lane]
        n = len(self.history)
        return {lane: round(sums[lane] / n, 1) for lane in sums}

    def busiest_lane(self) -> tuple[str, float]:
        throughput = self.lane_throughput()
        if not throughput:
            return "—", 0.0
        lane = max(throughput, key=throughput.get)
        return lane, throughput[lane]

    def average_wait_time(self) -> float:
        if not self._wait_history:
            return 0.0
        return round(sum(self._wait_history) / len(self._wait_history), 2)

    def signal_efficiency(self) -> float:
        if self.total_seconds <= 0:
            return 0.0
        green_ratio = self.green_seconds / self.total_seconds
        if not self.history:
            return round(green_ratio * 100, 1)
        avg_load = sum(h["total"] for h in self.history) / len(self.history)
        load_factor = min(avg_load / 50, 1.0)
        efficiency = green_ratio * (0.55 + 0.45 * load_factor) * 100
        return round(min(efficiency, 100.0), 1)

    def throughput_per_minute(self) -> float:
        if self.total_seconds <= 0:
            return 0.0
        rate = self.vehicles_served_total / max(self.total_seconds / 60, 0.01)
        return round(rate, 1)

    def lane_totals_for_chart(self) -> dict[str, list[int]]:
        return {
            lane: [h[lane] for h in self.history]
            for lane in ("North", "South", "East", "West")
        }

    def emergency_events_count(self) -> int:
        return self.emergency_count

    def emergency_frequency_series(self) -> tuple[list[int], list[int]]:
        """Cumulative emergency flag samples over time."""
        cumulative = 0
        xs, ys = [], []
        for i, h in enumerate(self.history):
            if h.get("emergency"):
                cumulative += 1
            xs.append(i)
            ys.append(cumulative)
        return xs, ys
