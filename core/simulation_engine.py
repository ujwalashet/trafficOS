"""Simulation orchestrator — ties FSM, queues, analytics, and scenarios."""

from core.adaptive_timing import congestion_level
from core.analytics import AnalyticsEngine
from core.fsm_engine import TrafficFSM
from core.queue_manager import QueueManager
from core.vehicle import VehicleType
from utils.scenarios import Scenario, get_profile


class SimulationEngine:
    """Central backend controller for the traffic management system."""

    def __init__(self):
        self.fsm = TrafficFSM()
        self.queues = QueueManager()
        self.analytics = AnalyticsEngine()
        self.scenario = Scenario.NORMAL
        self._profile = get_profile(Scenario.NORMAL)

    def set_scenario(self, scenario: Scenario):
        self.scenario = scenario
        self._profile = get_profile(scenario)
        self.queues.set_lane_blocked(
            self._profile.blocked_lane,
            blocked=self._profile.blocked_lane is not None,
        )

    def dispatch_emergency(self, lane: str, vehicle_type: str = "Ambulance") -> bool:
        if not self.fsm.activate_emergency(lane, vehicle_type):
            return False
        vtype_map = {
            "Ambulance": VehicleType.AMBULANCE,
            "Fire Truck": VehicleType.FIRE_TRUCK,
            "Police": VehicleType.POLICE,
            "Emergency": VehicleType.AMBULANCE,
        }
        self.queues.spawn_vehicle(
            lane,
            vtype_map.get(vehicle_type, VehicleType.AMBULANCE),
            speed_factor=self._profile.speed_factor,
        )
        return True

    def tick(self, delta_sec: float = 1.0):
        profile = self._profile

        for lane, rate in profile.spawn_rates.items():
            self.queues.try_spawn_random(
                lane, rate * delta_sec, speed_factor=profile.speed_factor
            )

        lane_stats = self.queues.get_lane_stats()
        self.fsm.update(lane_stats, speed_factor=profile.speed_factor)

        permissions = self.fsm.get_movement_permissions()
        self.queues.update(
            permissions,
            speed_factor=profile.speed_factor,
            emergency_override=self.fsm.is_emergency(),
            emergency_lane=self.fsm.emergency_lane,
        )

        traffic_data = self.queues.get_traffic_data()
        self.analytics.record(
            traffic_data,
            self.fsm.get_current_state(),
            emergency_active=self.fsm.is_emergency(),
            delta_sec=delta_sec,
            avg_wait=self.queues.average_wait_time(),
            vehicles_served=self.queues.total_exited,
        )

    def get_snapshot(self) -> dict:
        traffic = self.queues.get_traffic_data()
        total = sum(traffic.values())
        return {
            "fsm_state": self.fsm.get_current_state(),
            "timer": self.fsm.get_remaining_time(),
            "phase_duration": self.fsm.get_current_duration(),
            "ns_green": self.fsm.get_ns_green_duration(),
            "ew_green": self.fsm.get_ew_green_duration(),
            "traffic": traffic,
            "total_vehicles": total,
            "congestion": congestion_level(total),
            "throughput": self.analytics.throughput_per_minute(),
            "avg_wait": self.queues.average_wait_time(),
            "efficiency": self.analytics.signal_efficiency(),
            "vehicles": self.queues.get_render_vehicles(),
            "emergency_active": self.fsm.is_emergency(),
            "emergency_lane": self.fsm.emergency_lane,
            "emergency_vehicle": self.fsm.emergency_vehicle,
            "scenario": self.scenario.value,
            "blocked_lane": self._profile.blocked_lane,
        }
