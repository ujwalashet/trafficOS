import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from streamlit_autorefresh import st_autorefresh

from core.simulation_engine import SimulationEngine

st_autorefresh(interval=2000, key="analytics_refresh")

st.title("Analytics Dashboard")
st.caption("Congestion trends, lane density, wait times, emergency frequency, and throughput.")

if "sim" not in st.session_state:
    st.session_state.sim = SimulationEngine()

sim = st.session_state.sim
sim.tick(delta_sec=1.0)
snap = sim.get_snapshot()
analytics = sim.analytics

busiest_lane, busiest_avg = analytics.busiest_lane()

c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric("FSM State", snap["fsm_state"])
c2.metric("Throughput/min", snap["throughput"])
c3.metric("Busiest Lane", busiest_lane)
c4.metric("Avg Wait", f"{snap['avg_wait']}s")
c5.metric("Efficiency", f"{snap['efficiency']}%")
c6.metric("Emergencies", analytics.emergency_events_count())

st.markdown("---")

if len(analytics.history) < 2:
    st.info("Collecting samples — run Live Simulation or keep this page open.")
else:
    x_vals, congestion = analytics.congestion_series()
    trend_df = pd.DataFrame({"Tick": x_vals, "Queue Depth": congestion})
    fig_trend = px.area(
        trend_df, x="Tick", y="Queue Depth", title="Congestion Trend"
    )
    fig_trend.update_layout(template="plotly_dark")
    st.plotly_chart(fig_trend, use_container_width=True)

    col_a, col_b = st.columns(2)

    with col_a:
        _, waits = analytics.wait_time_series()
        wait_df = pd.DataFrame({"Tick": list(range(len(waits))), "Avg Wait (s)": waits})
        fig_wait = px.line(wait_df, x="Tick", y="Avg Wait (s)", title="Average Wait Time")
        fig_wait.update_layout(template="plotly_dark")
        st.plotly_chart(fig_wait, use_container_width=True)

    with col_b:
        _, em_freq = analytics.emergency_frequency_series()
        em_df = pd.DataFrame({"Tick": list(range(len(em_freq))), "Emergency Events": em_freq})
        fig_em = px.bar(em_df, x="Tick", y="Emergency Events", title="Emergency Frequency")
        fig_em.update_layout(template="plotly_dark")
        st.plotly_chart(fig_em, use_container_width=True)

    col_c, col_d = st.columns(2)

    with col_c:
        lane_tp = analytics.lane_throughput()
        tp_df = pd.DataFrame({"Lane": list(lane_tp.keys()), "Avg Queue": list(lane_tp.values())})
        fig_lanes = px.bar(tp_df, x="Lane", y="Avg Queue", title="Lane Density", color="Lane")
        fig_lanes.update_layout(template="plotly_dark", showlegend=False)
        st.plotly_chart(fig_lanes, use_container_width=True)

    with col_d:
        lane_series = analytics.lane_totals_for_chart()
        if lane_series.get("North"):
            multi_df = pd.DataFrame(lane_series)
            fig_multi = px.line(
                multi_df.reset_index().melt(id_vars="index", var_name="Lane", value_name="Count"),
                x="index", y="Count", color="Lane", title="Per-Lane Queue History",
            )
            fig_multi.update_layout(template="plotly_dark")
            st.plotly_chart(fig_multi, use_container_width=True)

    eff_fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=snap["efficiency"],
            title={"text": "Signal Efficiency %"},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": "#00FFA3"},
                "steps": [
                    {"range": [0, 40], "color": "#7f1d1d"},
                    {"range": [40, 70], "color": "#854d0e"},
                    {"range": [70, 100], "color": "#14532d"},
                ],
            },
        )
    )
    eff_fig.update_layout(template="plotly_dark", height=260)
    st.plotly_chart(eff_fig, use_container_width=True)

    st.subheader("Lane Snapshot")
    st.dataframe(
        pd.DataFrame([
            {"Lane": k, "Queue": v, "Max Wait": sim.queues.lanes[k].max_wait()}
            for k, v in snap["traffic"].items()
        ]),
        use_container_width=True,
        hide_index=True,
    )
