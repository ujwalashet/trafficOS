import streamlit as st
from streamlit_autorefresh import st_autorefresh

from components.intersection_view import draw_intersection
from core.simulation_engine import SimulationEngine
from utils.scenarios import Scenario, get_profile

st_autorefresh(interval=1000, key="scenario_refresh")

st.title("Scenario Testing")
st.caption("Controlled simulation profiles — rush hour, rain, accidents, school zones, night traffic.")

if "sim" not in st.session_state:
    st.session_state.sim = SimulationEngine()

sim = st.session_state.sim

scenario = st.selectbox(
    "Select scenario",
    [s.value for s in Scenario],
    format_func=lambda x: x,
)

sim.set_scenario(Scenario(scenario))
profile = get_profile(Scenario(scenario))

st.info(f"**{profile.name}:** {profile.description}")

col_info, col_rates = st.columns(2)
with col_info:
    st.markdown("**Parameters**")
    st.write(f"- Speed factor: `{profile.speed_factor}`")
    st.write(f"- Blocked lane: `{profile.blocked_lane or 'None'}`")
with col_rates:
    st.markdown("**Spawn rates (per tick)**")
    for lane, rate in profile.spawn_rates.items():
        st.write(f"- {lane}: `{rate:.0%}`")

sim.tick(delta_sec=1.0)
snap = sim.get_snapshot()

col1, col2 = st.columns([3, 1])

with col1:
    draw_intersection(
        snap["fsm_state"],
        snap["vehicles"],
        snap["traffic"],
        emergency_lane=snap["emergency_lane"],
        blocked_lane=snap["blocked_lane"],
    )

with col2:
    st.subheader("Scenario Metrics")
    st.metric("Scenario", scenario)
    st.metric("FSM State", snap["fsm_state"])
    st.metric("Total Queue", snap["total_vehicles"])
    st.metric("Congestion", snap["congestion"])
    st.metric("NS Green (adaptive)", f"{snap['ns_green']}s")
    st.metric("EW Green (adaptive)", f"{snap['ew_green']}s")
    st.metric("Avg Wait", f"{snap['avg_wait']}s")

    st.markdown("---")
    st.subheader("Test Emergency")
    if st.button("Dispatch Ambulance (North)", use_container_width=True):
        sim.dispatch_emergency("North", "Ambulance")
        st.rerun()

    if scenario == Scenario.ACCIDENT.value:
        st.warning("East lane blocked — observe rerouting pressure on West.")

    if scenario == Scenario.SCHOOL_ZONE.value:
        st.caption("Reduced speeds increase wait times despite lower volume.")

    if scenario == Scenario.RUSH_HOUR.value:
        st.caption("Adaptive timing should extend NS green under North queue pressure.")
