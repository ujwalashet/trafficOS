"""Emergency vehicle preemption — lane mapping and priority scheduling."""

LANE_TO_AXIS = {
    "North": "NS",
    "South": "NS",
    "East": "EW",
    "West": "EW",
}

AXIS_GREEN_STATE = {
    "NS": "NS_GREEN",
    "EW": "EW_GREEN",
}

AXIS_YELLOW_STATE = {
    "NS": "NS_YELLOW",
    "EW": "EW_YELLOW",
}

AXIS_LANES = {
    "NS": ("North", "South"),
    "EW": ("East", "West"),
}

VEHICLE_PRIORITY = {
    "Ambulance": 3,
    "Fire Truck": 2,
    "Police": 2,
    "Emergency": 1,
}

EMERGENCY_GREEN_DURATION = 12
EMERGENCY_COOLDOWN_SEC = 5


def lane_axis(lane: str) -> str:
    return LANE_TO_AXIS[lane]


def vehicle_priority(vehicle_type: str) -> int:
    return VEHICLE_PRIORITY.get(vehicle_type, 1)


def should_preempt(incoming_priority: int, active_priority: int) -> bool:
    return incoming_priority > active_priority


def lanes_for_state(state: str) -> tuple[str, ...]:
    """Lanes allowed to move for a given FSM state."""
    base = state.replace("EMERGENCY_", "")
    if base in ("NS_GREEN", "EMERGENCY_OVERRIDE"):
        if state == "EMERGENCY_OVERRIDE":
            return ()
        return ("North", "South")
    if base == "EW_GREEN":
        return ("East", "West")
    return ()
