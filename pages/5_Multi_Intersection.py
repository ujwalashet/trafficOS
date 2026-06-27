import streamlit as st
from streamlit_autorefresh import st_autorefresh

from components.intersection_view import draw_intersection, vehicles_from_counts
from core.coordinator import MultiIntersectionCoordinator
from utils.mock_data import TrafficPattern, generate_traffic_data

st_autorefresh(interval=1000, key="multi_int_refresh")

st.title("Multi-Intersection Coordination")
st.caption(
    "Distributed green-wave sync when corridor flow aligns across two intersections."
)

if "coordinator" not in st.session_state:
    st.session_state.coordinator = MultiIntersectionCoordinator()

coord = st.session_state.coordinator

with st.sidebar:
    st.subheader("Coordination")
    coord.sync_enabled = st.toggle("Enable green-wave sync", value=True)
    pattern = st.selectbox(
        "Traffic scenario (both intersections)",
        [p.value for p in TrafficPattern],
    )
    st.subheader("Emergency (per intersection)")
    int_choice = st.radio("Intersection", ["A", "B"], horizontal=True)
    em_lane = st.selectbox("Lane", ["North", "South", "East", "West"], key="multi_em_lane")
    em_vehicle = st.selectbox(
        "Vehicle",
        ["Ambulance", "Fire Truck", "Police"],
        key="multi_em_vehicle",
    )
    if st.button("Dispatch emergency"):
        if coord.activate_emergency(int_choice, em_lane, em_vehicle):
            st.toast(f"INT-{int_choice}: {em_vehicle} on {em_lane}")
            st.rerun()

traffic_a = generate_traffic_data(pattern=TrafficPattern(pattern), auto_time=False)
traffic_b = generate_traffic_data(pattern=TrafficPattern(pattern), auto_time=False)
traffic_b["North"] = min(120, traffic_b["North"] + traffic_a["South"] // 4)
traffic_b["South"] = max(5, traffic_b["South"] - 5)

coord.update(traffic_a, traffic_b)

st.info(f"**Coordinator:** {coord.last_sync_action}")

col_a, col_b = st.columns(2)

with col_a:
    st.subheader("Intersection A")
    fsm_a = coord.intersection_a
    if fsm_a.is_emergency():
        st.error(f"Emergency: {fsm_a.emergency_vehicle} @ {fsm_a.emergency_lane}")
    st.metric("State", fsm_a.get_current_state())
    st.metric("Timer", f"{fsm_a.get_remaining_time()}s")
    draw_intersection(
        fsm_a.get_current_state(),
        vehicles_from_counts(traffic_a),
        traffic_a,
        emergency_lane=fsm_a.emergency_lane,
        intersection_label="INT-A",
    )

with col_b:
    st.subheader("Intersection B")
    fsm_b = coord.intersection_b
    if fsm_b.is_emergency():
        st.error(f"Emergency: {fsm_b.emergency_vehicle} @ {fsm_b.emergency_lane}")
    st.metric("State", fsm_b.get_current_state())
    st.metric("Timer", f"{fsm_b.get_remaining_time()}s")
    draw_intersection(
        fsm_b.get_current_state(),
        vehicles_from_counts(traffic_b),
        traffic_b,
        emergency_lane=fsm_b.emergency_lane,
        intersection_label="INT-B",
    )

st.markdown("---")
st.subheader("Distributed coordination log")
if coord.sync_events:
    for msg in reversed(coord.sync_events[-8:]):
        st.caption(msg)
else:
    st.caption("No sync events yet — enable sync and run with moderate corridor load.")
