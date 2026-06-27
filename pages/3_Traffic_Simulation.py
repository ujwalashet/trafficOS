import streamlit as st
from streamlit_autorefresh import st_autorefresh

from components.intersection_view import draw_intersection
from core.simulation_engine import SimulationEngine
from utils.scenarios import Scenario, get_profile

st_autorefresh(interval=1000, key="traffic_refresh")

st.title("Live Traffic Simulation")
st.caption("Queue-based vehicle lifecycle with FSM signal control and adaptive timing.")

if "sim" not in st.session_state:
    st.session_state.sim = SimulationEngine()

sim = st.session_state.sim

with st.sidebar:
    st.subheader("Scenario")
    scenario_name = st.selectbox("Profile", [s.value for s in Scenario])
    sim.set_scenario(Scenario(scenario_name))
    profile = get_profile(Scenario(scenario_name))
    st.caption(profile.description)
    if profile.blocked_lane:
        st.warning(f"Blocked lane: {profile.blocked_lane}")

sim.tick(delta_sec=1.0)
snap = sim.get_snapshot()

col_road, col_panel = st.columns([3, 1])

with col_road:
    draw_intersection(
        snap["fsm_state"],
        snap["vehicles"],
        snap["traffic"],
        emergency_lane=snap["emergency_lane"],
        blocked_lane=snap["blocked_lane"],
    )

with col_panel:
    st.subheader("Control Panel")

    if snap["emergency_active"]:
        st.error(f"EMERGENCY — {snap['emergency_vehicle']} @ {snap['emergency_lane']}")
    else:
        st.success(f"State: {snap['fsm_state']}")

    m1, m2 = st.columns(2)
    m1.metric("Timer", f"{snap['timer']}s")
    m2.metric("Phase", f"{snap['phase_duration']}s")

    st.metric("Adaptive NS Green", f"{snap['ns_green']}s")
    st.metric("Adaptive EW Green", f"{snap['ew_green']}s")

    st.markdown("---")
    st.subheader("Traffic Metrics")
    st.metric("Total Vehicles", snap["total_vehicles"])
    st.metric("Avg Wait Time", f"{snap['avg_wait']}s")
    st.metric("Throughput / min", snap["throughput"])

    cong = snap["congestion"]
    if cong == "Critical":
        st.error(f"Congestion: {cong}")
    elif cong == "Moderate":
        st.warning(f"Congestion: {cong}")
    else:
        st.success(f"Congestion: {cong}")

    st.markdown("---")
    st.subheader("Emergency Dispatch")
    em_lane = st.selectbox("Approach", ["North", "South", "East", "West"])
    em_type = st.selectbox("Vehicle", ["Ambulance", "Fire Truck", "Police"])

    if st.button("Dispatch", type="primary", use_container_width=True):
        if sim.dispatch_emergency(em_lane, em_type):
            st.toast(f"{em_type} dispatched — FSM preempted")
            st.rerun()
        else:
            st.warning("Override rejected (cooldown / priority)")

    if snap["emergency_active"] and st.button("Clear Emergency", use_container_width=True):
        sim.fsm.clear_emergency()
        st.rerun()

    if sim.fsm.emergency_log:
        st.markdown("---")
        st.caption("Recent events")
        for e in reversed(sim.fsm.emergency_log[-4:]):
            st.caption(f"{e['event']}: {e.get('vehicle')} @ {e.get('lane')}")
