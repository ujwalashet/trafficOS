"""
Traffic FSM — Theory of Computation state-transition system.

States: NS_GREEN, NS_YELLOW, ALL_RED, EW_GREEN, EW_YELLOW, EMERGENCY_OVERRIDE
Transitions driven by: timers, queue pressure, wait time, emergency events.
"""

import time

from core.adaptive_timing import calculate_green_duration
from core.config import (
    ALL_RED_TIME,
    DEFAULT_YELLOW_TIME,
    EMERGENCY_GREEN_TIME,
)
from core.emergency import (
    AXIS_GREEN_STATE,
    EMERGENCY_COOLDOWN_SEC,
    lane_axis,
    should_preempt,
    vehicle_priority,
)

# Normal cycle (ALL_RED inserted between phase changes)
NORMAL_CYCLE = [
    "NS_GREEN",
    "NS_YELLOW",
    "ALL_RED",
    "EW_GREEN",
    "EW_YELLOW",
    "ALL_RED",
]

# (from_state, event) -> to_state — explicit transition table (TOC)
TRANSITION_TABLE: dict[tuple[str, str], str] = {
    ("NS_GREEN", "TIMER_EXPIRED"): "NS_YELLOW",
    ("NS_YELLOW", "TIMER_EXPIRED"): "ALL_RED",
    ("ALL_RED", "TIMER_EXPIRED_NS_DONE"): "EW_GREEN",
    ("ALL_RED", "TIMER_EXPIRED_EW_DONE"): "NS_GREEN",
    ("EW_GREEN", "TIMER_EXPIRED"): "EW_YELLOW",
    ("EW_YELLOW", "TIMER_EXPIRED"): "ALL_RED",
    ("EMERGENCY_OVERRIDE", "TIMER_EXPIRED"): "ALL_RED",
}

# Emergency preemption edges from any operational state
for _state in NORMAL_CYCLE + ["EMERGENCY_OVERRIDE"]:
    TRANSITION_TABLE[(_state, "EMERGENCY_REQUEST")] = "EMERGENCY_OVERRIDE"


class TrafficFSM:
    def __init__(self, intersection_id: str = "INT-1"):
        self.intersection_id = intersection_id
        self.states = NORMAL_CYCLE + ["EMERGENCY_OVERRIDE"]
        self.current_state = "NS_GREEN"
        self.last_switch_time = time.time()
        self.transition_log: list[dict] = []

        self.timings: dict[str, int] = {
            "NS_GREEN": 10,
            "NS_YELLOW": DEFAULT_YELLOW_TIME,
            "ALL_RED": ALL_RED_TIME,
            "EW_GREEN": 10,
            "EW_YELLOW": DEFAULT_YELLOW_TIME,
            "EMERGENCY_OVERRIDE": EMERGENCY_GREEN_TIME,
        }

        self._all_red_next = "EW_GREEN"
        self.emergency_lane: str | None = None
        self.emergency_axis: str | None = None
        self.emergency_vehicle: str | None = None
        self.emergency_priority = 0
        self.emergency_cooldown_until = 0.0
        self.emergency_log: list[dict] = []
        self.resume_state = "NS_GREEN"

    @property
    def emergency_active(self) -> bool:
        return self.current_state == "EMERGENCY_OVERRIDE"

    def is_emergency(self) -> bool:
        return self.emergency_active

    def _transition(self, event: str, reason: str = ""):
        key = (self.current_state, event)
        if key not in TRANSITION_TABLE:
            return
        prev = self.current_state
        nxt = TRANSITION_TABLE[key]

        if prev == "ALL_RED" and event == "TIMER_EXPIRED":
            nxt = self._all_red_next

        self.current_state = nxt
        self.last_switch_time = time.time()

        self.transition_log.append(
            {
                "time": time.time(),
                "from": prev,
                "to": nxt,
                "event": event,
                "reason": reason,
            }
        )
        if len(self.transition_log) > 80:
            self.transition_log.pop(0)

    def adaptive_timings(self, lane_stats: dict, *, speed_factor: float = 1.0):
        if self.emergency_active:
            return
        self.timings["NS_GREEN"] = calculate_green_duration(
            "NS", lane_stats, speed_factor=speed_factor
        )
        self.timings["EW_GREEN"] = calculate_green_duration(
            "EW", lane_stats, speed_factor=speed_factor
        )

    def activate_emergency(self, lane: str, vehicle_type: str = "Ambulance") -> bool:
        now = time.time()
        if now < self.emergency_cooldown_until:
            return False

        incoming = vehicle_priority(vehicle_type)
        if self.emergency_active and not should_preempt(incoming, self.emergency_priority):
            return False

        if not self.emergency_active:
            self.resume_state = self._next_green_after(self.current_state)

        self.emergency_lane = lane
        self.emergency_axis = lane_axis(lane)
        self.emergency_vehicle = vehicle_type
        self.emergency_priority = incoming

        prev = self.current_state
        self._transition("EMERGENCY_REQUEST", f"{vehicle_type} on {lane}")
        self._log_emergency("ACTIVATED", lane, vehicle_type)
        return True

    def clear_emergency(self):
        if not self.emergency_active:
            return
        self._end_emergency()

    def _end_emergency(self):
        self._log_emergency("CLEARED", self.emergency_lane, self.emergency_vehicle)
        self._all_red_next = self.resume_state
        self._transition("TIMER_EXPIRED", "emergency clearance complete")
        self.emergency_lane = None
        self.emergency_axis = None
        self.emergency_vehicle = None
        self.emergency_priority = 0
        self.emergency_cooldown_until = time.time() + EMERGENCY_COOLDOWN_SEC

    def _next_green_after(self, state: str) -> str:
        if state in ("NS_GREEN", "NS_YELLOW"):
            return "NS_GREEN"
        if state in ("EW_GREEN", "EW_YELLOW"):
            return "EW_GREEN"
        return "NS_GREEN"

    def _timer_event(self) -> str:
        if self.current_state == "ALL_RED":
            if self._all_red_next == "EW_GREEN":
                return "TIMER_EXPIRED_NS_DONE"
            return "TIMER_EXPIRED_EW_DONE"
        return "TIMER_EXPIRED"

    def _should_extend_green(self, lane_stats: dict) -> bool:
        """Extend green if same-axis queues still have high wait (density trigger)."""
        state = self.current_state
        if state == "NS_GREEN":
            wait = max(
                lane_stats["North"]["max_wait"],
                lane_stats["South"]["max_wait"],
            )
            q = lane_stats["North"]["count"] + lane_stats["South"]["count"]
            return q >= 4 and wait > 12
        if state == "EW_GREEN":
            wait = max(
                lane_stats["East"]["max_wait"],
                lane_stats["West"]["max_wait"],
            )
            q = lane_stats["East"]["count"] + lane_stats["West"]["count"]
            return q >= 4 and wait > 12
        return False

    def update(self, lane_stats: dict, *, speed_factor: float = 1.0):
        self.adaptive_timings(lane_stats, speed_factor=speed_factor)

        elapsed = time.time() - self.last_switch_time
        duration = self.timings.get(self.current_state, 3)

        if elapsed < duration:
            if (
                self._should_extend_green(lane_stats)
                and "GREEN" in self.current_state
                and duration - elapsed <= 2
            ):
                self.timings[self.current_state] = min(
                    self.timings[self.current_state] + 2,
                    30,
                )
            return

        if self.current_state == "EMERGENCY_OVERRIDE":
            self._end_emergency()
            return

        if self.current_state == "NS_YELLOW":
            self._all_red_next = "EW_GREEN"
        elif self.current_state == "EW_YELLOW":
            self._all_red_next = "NS_GREEN"

        self._transition(self._timer_event(), "timer / queue evaluation")

    def get_movement_permissions(self) -> dict[str, bool]:
        """Which lanes may move under current signal state."""
        perms = {lane: False for lane in ("North", "South", "East", "West")}

        if self.current_state == "NS_GREEN":
            perms["North"] = perms["South"] = True
        elif self.current_state == "EW_GREEN":
            perms["East"] = perms["West"] = True
        elif self.current_state == "EMERGENCY_OVERRIDE" and self.emergency_axis:
            for lane in ("North", "South") if self.emergency_axis == "NS" else ("East", "West"):
                perms[lane] = True
        return perms

    def get_current_state(self) -> str:
        return self.current_state

    def get_display_state(self) -> str:
        return self.current_state

    def get_remaining_time(self) -> int:
        elapsed = time.time() - self.last_switch_time
        duration = self.timings.get(self.current_state, 3)
        return max(duration - int(elapsed), 0)

    def get_current_duration(self) -> int:
        return self.timings.get(self.current_state, 3)

    def get_ns_green_duration(self) -> int:
        return self.timings["NS_GREEN"]

    def get_ew_green_duration(self) -> int:
        return self.timings["EW_GREEN"]

    def next_state(self):
        """Manual advance for FSM visualizer."""
        if self.emergency_active:
            self._end_emergency()
            return
        if self.current_state == "NS_YELLOW":
            self._all_red_next = "EW_GREEN"
        elif self.current_state == "EW_YELLOW":
            self._all_red_next = "NS_GREEN"
        self._transition(self._timer_event(), "manual step")

    def align_to_green(self, axis: str):
        if self.emergency_active:
            return
        target = AXIS_GREEN_STATE.get(axis)
        if target and self.current_state != target:
            remaining = self.get_remaining_time()
            if remaining > 2:
                self.last_switch_time = time.time() - (
                    self.timings[self.current_state] - 2
                )

    def _log_emergency(self, event: str, lane: str | None, vehicle: str | None):
        self.emergency_log.append(
            {
                "time": time.time(),
                "event": event,
                "lane": lane,
                "vehicle": vehicle,
                "state": self.current_state,
                "intersection": self.intersection_id,
            }
        )
        if len(self.emergency_log) > 50:
            self.emergency_log.pop(0)

    @staticmethod
    def get_transition_table() -> dict[tuple[str, str], str]:
        return dict(TRANSITION_TABLE)

    @staticmethod
    def get_normal_cycle() -> list[str]:
        return list(NORMAL_CYCLE)
