"""Lane queue management — spawn, stop-line, spacing, lifecycle."""

import random

from core.config import (
    BASE_SPEED,
    EMERGENCY_SPEED,
    MAX_VEHICLES_PER_LANE,
    RAIN_SPEED_FACTOR,
    STOP_LINE,
    VEHICLE_SPACING,
)
from core.vehicle import (
    LANE_DIRECTION,
    VEHICLE_COLORS,
    Vehicle,
    VehicleState,
    VehicleType,
)


class LaneQueue:
    def __init__(self, lane: str):
        self.lane = lane
        self.direction = LANE_DIRECTION[lane]
        self.vehicles: list[Vehicle] = []
        self.blocked = False

    def count(self) -> int:
        return len([v for v in self.vehicles if v.state != VehicleState.EXITED])

    def max_wait(self) -> float:
        waiting = [v.wait_time for v in self.vehicles if v.state in (
            VehicleState.STOPPED, VehicleState.QUEUED
        )]
        return max(waiting) if waiting else 0.0

    def spawn(
        self,
        *,
        vehicle_type: VehicleType = VehicleType.CAR,
        speed: float = BASE_SPEED,
    ) -> Vehicle | None:
        if self.blocked and vehicle_type == VehicleType.CAR:
            return None
        if self.count() >= MAX_VEHICLES_PER_LANE:
            return None

        v = Vehicle(
            lane=self.lane,
            direction=self.direction,
            vehicle_type=vehicle_type,
            speed=speed,
            color=VEHICLE_COLORS[vehicle_type],
            position=max(0, 5 - random.uniform(0, 4)),
            state=VehicleState.SPAWNED,
        )
        self.vehicles.append(v)
        return v

    def _stop_position(self, index: int) -> float:
        return STOP_LINE - index * VEHICLE_SPACING

    def update(
        self,
        can_move: bool,
        *,
        speed_factor: float = 1.0,
        emergency_override: bool = False,
    ):
        active = [v for v in self.vehicles if v.state != VehicleState.EXITED]
        active.sort(key=lambda v: v.position, reverse=True)

        for i, vehicle in enumerate(active):
            stop_at = self._stop_position(i)
            eff_speed = vehicle.speed * speed_factor
            if vehicle.is_emergency:
                eff_speed = EMERGENCY_SPEED * speed_factor

            move_allowed = can_move or (emergency_override and vehicle.is_emergency)

            if move_allowed:
                vehicle.position += eff_speed * 0.08
                vehicle.update_state(True, False)
            elif vehicle.position >= stop_at - 1:
                vehicle.position = min(vehicle.position, stop_at)
                vehicle.update_state(False, True)
            else:
                vehicle.update_state(False, False)

            if vehicle.position > 108:
                vehicle.state = VehicleState.EXITED

        self.vehicles = [v for v in self.vehicles if v.state != VehicleState.EXITED]


class QueueManager:
    def __init__(self):
        self.lanes: dict[str, LaneQueue] = {
            lane: LaneQueue(lane) for lane in ("North", "South", "East", "West")
        }
        self.total_spawned = 0
        self.total_exited = 0

    def set_lane_blocked(self, lane: str | None, blocked: bool):
        if lane and lane in self.lanes:
            self.lanes[lane].blocked = blocked

    def spawn_vehicle(
        self,
        lane: str,
        vehicle_type: VehicleType = VehicleType.CAR,
        *,
        speed_factor: float = 1.0,
    ) -> Vehicle | None:
        speed = BASE_SPEED * speed_factor
        v = self.lanes[lane].spawn(vehicle_type=vehicle_type, speed=speed)
        if v:
            self.total_spawned += 1
        return v

    def try_spawn_random(self, lane: str, probability: float, speed_factor: float = 1.0):
        if random.random() < probability:
            self.spawn_vehicle(lane, speed_factor=speed_factor)

    def update(
        self,
        permissions: dict[str, bool],
        *,
        speed_factor: float = 1.0,
        emergency_override: bool = False,
        emergency_lane: str | None = None,
    ):
        for lane, queue in self.lanes.items():
            em_override = emergency_override and lane == emergency_lane
            queue.update(
                permissions.get(lane, False),
                speed_factor=speed_factor,
                emergency_override=em_override or (
                    emergency_override and queue.lane == emergency_lane
                ),
            )
        self.total_exited = self.total_spawned - self.total_vehicle_count()

    def total_vehicle_count(self) -> int:
        return sum(q.count() for q in self.lanes.values())

    def get_lane_stats(self) -> dict:
        return {
            lane: {"count": q.count(), "max_wait": q.max_wait()}
            for lane, q in self.lanes.items()
        }

    def get_traffic_data(self) -> dict[str, int]:
        return {lane: q.count() for lane, q in self.lanes.items()}

    def get_render_vehicles(self) -> list[dict]:
        """Flatten vehicles for UI rendering."""
        out = []
        for queue in self.lanes.values():
            for v in queue.vehicles:
                moving = v.state in (VehicleState.MOVING, VehicleState.CROSSING)
                if v.is_emergency or moving:
                    color = v.color
                elif v.state == VehicleState.STOPPED:
                    color = "#991B1B" if not moving else v.color
                else:
                    color = "#4B5563"
                out.append(
                    {
                        "id": v.id,
                        "lane": v.lane,
                        "direction": v.direction,
                        "position": round(v.position, 1),
                        "color": color,
                        "moving": moving,
                        "is_emergency": v.is_emergency,
                        "state": v.state.value,
                        "wait_time": round(v.wait_time, 1),
                    }
                )
        return out

    def average_wait_time(self) -> float:
        waits = []
        for q in self.lanes.values():
            for v in q.vehicles:
                if v.wait_time > 0:
                    waits.append(v.wait_time)
        return round(sum(waits) / len(waits), 2) if waits else 0.0
