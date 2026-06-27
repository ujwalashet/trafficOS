"""Scenario definitions — controlled traffic simulation profiles."""

from dataclasses import dataclass
from enum import Enum


class Scenario(str, Enum):
    NORMAL = "Normal"
    RUSH_HOUR = "Rush Hour"
    RAIN = "Rain"
    ACCIDENT = "Accident"
    SCHOOL_ZONE = "School Zone"
    NIGHT = "Night Traffic"


@dataclass
class ScenarioProfile:
    name: str
    description: str
    spawn_rates: dict[str, float]
    speed_factor: float
    blocked_lane: str | None = None
    emergency_spawn_chance: float = 0.0


PROFILES: dict[Scenario, ScenarioProfile] = {
    Scenario.NORMAL: ScenarioProfile(
        name="Normal",
        description="Balanced four-way flow with moderate spawn rates.",
        spawn_rates={
            "North": 0.22,
            "South": 0.22,
            "East": 0.22,
            "West": 0.22,
        },
        speed_factor=1.0,
    ),
    Scenario.RUSH_HOUR: ScenarioProfile(
        name="Rush Hour",
        description="Morning commute — heavy Northbound, elevated East/West office traffic.",
        spawn_rates={
            "North": 0.55,
            "South": 0.15,
            "East": 0.42,
            "West": 0.38,
        },
        speed_factor=0.85,
    ),
    Scenario.RAIN: ScenarioProfile(
        name="Rain",
        description="Wet roads reduce speed; queues build on all approaches.",
        spawn_rates={
            "North": 0.35,
            "South": 0.35,
            "East": 0.35,
            "West": 0.35,
        },
        speed_factor=0.65,
    ),
    Scenario.ACCIDENT: ScenarioProfile(
        name="Accident",
        description="East lane blocked — congestion spills to adjacent approaches.",
        spawn_rates={
            "North": 0.30,
            "South": 0.28,
            "East": 0.08,
            "West": 0.45,
        },
        speed_factor=0.75,
        blocked_lane="East",
    ),
    Scenario.SCHOOL_ZONE: ScenarioProfile(
        name="School Zone",
        description="Reduced speeds near crossing; periodic North/South peaks.",
        spawn_rates={
            "North": 0.40,
            "South": 0.40,
            "East": 0.18,
            "West": 0.18,
        },
        speed_factor=0.55,
    ),
    Scenario.NIGHT: ScenarioProfile(
        name="Night Traffic",
        description="Sparse overnight platooning with long green gaps.",
        spawn_rates={
            "North": 0.08,
            "South": 0.08,
            "East": 0.10,
            "West": 0.10,
        },
        speed_factor=1.1,
    ),
}


def get_profile(scenario: Scenario) -> ScenarioProfile:
    return PROFILES[scenario]
