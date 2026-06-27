import streamlit as st
from graphviz import Digraph

from core.fsm_engine import TrafficFSM
from core.simulation_engine import SimulationEngine

st.title("FSM Visualization")
st.caption("Theory of Computation — explicit state transitions and preemption edges.")

if "sim" not in st.session_state:
    st.session_state.sim = SimulationEngine()

sim = st.session_state.sim
fsm = sim.fsm
lane_stats = sim.queues.get_lane_stats()
fsm.update(lane_stats, speed_factor=sim._profile.speed_factor)

st.subheader(f"Live State: {fsm.get_current_state()}")

if fsm.is_emergency():
    st.error(
        f"EMERGENCY_OVERRIDE — {fsm.emergency_vehicle} on {fsm.emergency_lane} "
        f"({fsm.get_remaining_time()}s)"
    )

col1, col2 = st.columns(2)
with col1:
    if st.button("Manual Next State"):
        fsm.next_state()
        st.rerun()
with col2:
    if st.button("Simulate Tick"):
        sim.tick()
        st.rerun()

dot = Digraph()
dot.attr(rankdir="TB", bgcolor="transparent")

state_colors = {
    "NS_GREEN": "#86EFAC",
    "NS_YELLOW": "#FDE047",
    "ALL_RED": "#FCA5A5",
    "EW_GREEN": "#86EFAC",
    "EW_YELLOW": "#FDE047",
    "EMERGENCY_OVERRIDE": "#F87171",
}

for state in fsm.states:
    fill = state_colors.get(state, "white")
    bold = state == fsm.get_current_state()
    dot.node(
        state,
        style="filled",
        fillcolor=fill,
        penwidth="3" if bold else "1",
        fontname="Arial",
    )

cycle = TrafficFSM.get_normal_cycle()
for i, state in enumerate(cycle):
    nxt = cycle[(i + 1) % len(cycle)]
    label = ""
    if state.endswith("GREEN"):
        label = "timer / queue"
    elif state.endswith("YELLOW"):
        label = "timer"
    elif state == "ALL_RED":
        label = "clearance"
    dot.edge(state, nxt, label=label, fontname="Arial", fontsize="10")

dot.node(
    "EMERGENCY_OVERRIDE",
    shape="doubleoctagon",
    style="filled",
    fillcolor="#DC2626",
    fontcolor="white",
)

for state in cycle:
    if "GREEN" in state or state == "ALL_RED":
        dot.edge(state, "EMERGENCY_OVERRIDE", style="dashed", color="red", label="emergency")
dot.edge("EMERGENCY_OVERRIDE", "ALL_RED", style="dashed", color="darkgreen", label="cleared")

st.graphviz_chart(dot)

st.markdown("---")
st.markdown("### Theory of Computation Concepts")

st.markdown("""
- **Finite State Machine (FSM):** The controller is a deterministic FSM with a finite set
  of signal phases. Each state represents a valid intersection configuration.
- **Alphabet (inputs):** Timer expiry, queue pressure, wait-time threshold, emergency request.
- **Transition function δ:** Defined explicitly in `TRANSITION_TABLE` — `(state, event) → next_state`.
- **ALL_RED clearance:** Safety inter-state ensuring conflicting flows never overlap (deadlock prevention).
- **EMERGENCY_OVERRIDE:** Preemption interrupt — any state can transition to override on emergency input;
  after clearance the FSM returns via ALL_RED to the normal cycle.
""")

st.markdown("### Transition Table (excerpt)")
table = TrafficFSM.get_transition_table()
rows = [{"From": k[0], "Event": k[1], "To": v} for k, v in sorted(table.items())[:12]]
st.dataframe(rows, use_container_width=True, hide_index=True)

st.markdown("### Adaptive Timings")
st.json({k: v for k, v in fsm.timings.items()})

if fsm.transition_log:
    st.markdown("### Recent Transitions")
    st.dataframe(
        list(reversed(fsm.transition_log[-8:])),
        use_container_width=True,
        hide_index=True,
    )
