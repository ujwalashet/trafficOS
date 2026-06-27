import streamlit as st
from styles.theme import load_css

st.set_page_config(
    page_title="TrafficOS",
    page_icon="🚦",
    layout="wide",
)

load_css()

st.title("TrafficOS")
st.subheader("Smart Traffic Management System")

st.markdown("---")

st.markdown("""
A **Theory of Computation–driven** traffic controller simulating a four-way intersection with:

- **6-state FSM** — NS_GREEN, NS_YELLOW, ALL_RED, EW_GREEN, EW_YELLOW, EMERGENCY_OVERRIDE
- **Queue-based vehicles** — spawn, stop-line, spacing, lifecycle model
- **Adaptive signal timing** — greens adjust to queue depth and wait time
- **Emergency preemption** — ambulance / fire / police priority clearance
- **Scenario testing** — rush hour, rain, accidents, school zones, night traffic
- **Analytics** — congestion, throughput, wait times, signal efficiency
""")

st.markdown("### Pages")

st.markdown("""
| Page | Purpose |
|------|---------|
| **Live Simulation** | Intersection view + control panel + emergency dispatch |
| **FSM Visualizer** | State diagram, transition table, TOC concepts |
| **Analytics Dashboard** | Charts for congestion, wait, emergencies, throughput |
| **Scenario Testing** | Controlled traffic profiles and stress tests |
| **Architecture** | Backend modules, algorithms, project structure |
""")

st.code("streamlit run app.py", language="bash")
