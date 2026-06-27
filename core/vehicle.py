"""Vehicle model — lifecycle and attributes for queue simulation."""

from dataclasses import dataclass, field
from enum import Enum
import itertools
import time


class VehicleState(str, Enum):
    SPAWNED = "spawned"
    QUEUED = "queued"
    STOPPED = "stopped"
    MOVING = "moving"
    CROSSING = "crossing"
    EXITED = "exited"


class VehicleType(str, Enum):
    CAR = "car"
    AMBULANCE = "ambulance"
    FIRE_TRUCK = "fire_truck"
    POLICE = "police"


_ID_COUNTER = itertools.count(1)


@dataclass
class Vehicle:
    lane: str
    direction: str
    vehicle_type: VehicleType = VehicleType.CAR
    position: float = 0.0
    speed: float = 14.0
    wait_time: float = 0.0
    state: VehicleState = VehicleState.SPAWNED
    id: int = field(default_factory=lambda: next(_ID_COUNTER))
    spawned_at: float = field(default_factory=time.time)
    color: str = "#3B82F6"

    @property
    def is_emergency(self) -> bool:
        return self.vehicle_type != VehicleType.CAR

    def update_state(self, can_move: bool, at_stop: bool):
        if self.state == VehicleState.EXITED:
            return
        if can_move:
            self.state = (
                VehicleState.CROSSING if self.position >= 82 else VehicleState.MOVING
            )
        elif at_stop:
            self.state = VehicleState.STOPPED
            self.wait_time += 1.0
        else:
            self.state = VehicleState.QUEUED


VEHICLE_COLORS = {
    VehicleType.CAR: "#3B82F6",
    VehicleType.AMBULANCE: "#FFFFFF",
    VehicleType.FIRE_TRUCK: "#EF4444",
    VehicleType.POLICE: "#1E40AF",
}

LANE_DIRECTION = {
    "North": "north",
    "South": "south",
    "East": "east",
    "West": "west",
}
