"""Multi-intersection coordination — distributed phase alignment."""

from core.fsm_engine import TrafficFSM


class MultiIntersectionCoordinator:
    """
    Coordinates two intersections for green-wave style synchronization
    when dominant traffic flow aligns on the same corridor axis.
    """

    def __init__(self):
        self.intersection_a = TrafficFSM(intersection_id="INT-A")
        self.intersection_b = TrafficFSM(intersection_id="INT-B")
        self.sync_enabled = True
        self.last_sync_action = "—"
        self.sync_events: list[str] = []

    def _dominant_axis(self, traffic_data: dict[str, int]) -> str:
        ns = traffic_data["North"] + traffic_data["South"]
        ew = traffic_data["East"] + traffic_data["West"]
        return "NS" if ns >= ew else "EW"

    def _corridor_load(self, traffic_data: dict[str, int], axis: str) -> int:
        if axis == "NS":
            return traffic_data["North"] + traffic_data["South"]
        return traffic_data["East"] + traffic_data["West"]

    def _synchronize(self, traffic_a: dict, traffic_b: dict):
        axis_a = self._dominant_axis(traffic_a)
        axis_b = self._dominant_axis(traffic_b)

        if axis_a != axis_b:
            self.last_sync_action = "Flows diverge — independent timing"
            return

        load_a = self._corridor_load(traffic_a, axis_a)
        load_b = self._corridor_load(traffic_b, axis_b)
        if load_a < 40 and load_b < 40:
            self.last_sync_action = "Low corridor load — sync idle"
            return

        leader = self.intersection_a
        follower = self.intersection_b
        if load_b > load_a:
            leader, follower = follower, leader

        leader_green = f"{axis_a}_GREEN"
        if leader.get_display_state() == leader_green:
            if follower.get_display_state() != leader_green:
                follower.align_to_green(axis_a)
                msg = f"Green wave: aligned {follower.intersection_id} to {axis_a}"
                self.last_sync_action = msg
                self._log_sync(msg)
            else:
                self.last_sync_action = f"Corridor {axis_a} in sync at both intersections"
        else:
            self.last_sync_action = f"Leader preparing {axis_a} — follower tracking"

    def _log_sync(self, message: str):
        self.sync_events.append(message)
        if len(self.sync_events) > 30:
            self.sync_events.pop(0)

    @staticmethod
    def _to_lane_stats(traffic: dict[str, int]) -> dict:
        return {
            lane: {"count": count, "max_wait": round(count * 2.5, 1)}
            for lane, count in traffic.items()
        }

    def update(self, traffic_a: dict, traffic_b: dict):
        self.intersection_a.update(self._to_lane_stats(traffic_a))
        self.intersection_b.update(self._to_lane_stats(traffic_b))

        if self.sync_enabled and not (
            self.intersection_a.is_emergency() or self.intersection_b.is_emergency()
        ):
            self._synchronize(traffic_a, traffic_b)

    def activate_emergency(
        self, intersection: str, lane: str, vehicle_type: str = "Ambulance"
    ) -> bool:
        fsm = (
            self.intersection_a
            if intersection == "A"
            else self.intersection_b
        )
        return fsm.activate_emergency(lane, vehicle_type)
