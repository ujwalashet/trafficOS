import streamlit as st
import pandas as pd
import plotly.express as px

from core.simulation_engine import SimulationEngine

st.title("System Overview")

st.caption("Quick snapshot — use Live Simulation for the full control panel.")

if "sim" not in st.session_state:
    st.session_state.sim = SimulationEngine()

sim = st.session_state.sim
sim.tick()
snap = sim.get_snapshot()

c1, c2, c3, c4 = st.columns(4)
c1.metric("FSM State", snap["fsm_state"])
c2.metric("Vehicles", snap["total_vehicles"])
c3.metric("Avg Wait", f"{snap['avg_wait']}s")
c4.metric("Throughput/min", snap["throughput"])

traffic_df = pd.DataFrame({
    "Lane": list(snap["traffic"].keys()),
    "Queue": list(snap["traffic"].values()),
})

fig = px.bar(traffic_df, x="Lane", y="Queue", title="Current Lane Queues", color="Lane")
fig.update_layout(template="plotly_dark")
st.plotly_chart(fig, use_container_width=True)

st.info("Open **Live Simulation** for the intersection view and emergency controls.")
