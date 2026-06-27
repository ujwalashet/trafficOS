import streamlit as st

st.title("System Architecture")
st.caption("Backend modules, FSM workflow, and technologies — TrafficOS Smart Traffic Management System.")

st.markdown("---")

st.markdown("""
## Overview

TrafficOS simulates an **intelligent four-way intersection controller** using Theory of
Computation (TOC) concepts, modular backend services, and a Streamlit frontend. The system
models real signal behavior: adaptive greens, clearance intervals, emergency preemption,
and queue-based vehicle movement.
""")

st.markdown("## Backend Modules")

st.markdown("""
| Module | Path | Responsibility |
|--------|------|----------------|
| **SimulationEngine** | `core/simulation_engine.py` | Orchestrates FSM, queues, analytics per tick |
| **TrafficFSM** | `core/fsm_engine.py` | 6-state FSM with explicit transition table |
| **QueueManager** | `core/queue_manager.py` | Per-lane queues, spawn, stop-line, spacing |
| **Vehicle** | `core/vehicle.py` | Lifecycle model: spawn → queue → stop → move → exit |
| **Adaptive Timing** | `core/adaptive_timing.py` | Green duration from queue depth & wait time |
| **Emergency** | `core/emergency.py` | Preemption priority, lane-axis mapping |
| **Analytics** | `core/analytics.py` | Rolling KPIs, congestion & wait series |
| **Scenarios** | `utils/scenarios.py` | Rush hour, rain, accident, school zone, night |
| **Intersection View** | `components/intersection_view.py` | HTML/CSS renderer from queue positions |
""")

st.markdown("## FSM Workflow")

st.markdown("""
```
NS_GREEN → NS_YELLOW → ALL_RED → EW_GREEN → EW_YELLOW → ALL_RED → (repeat)
                ↑                                    ↑
                └──── EMERGENCY_OVERRIDE (from any) ─┘
                              ↓
                          ALL_RED → resume cycle
```

**Transition inputs:** timer expiry, queue pressure (green extension), emergency request.

**ALL_RED** is a safety clearance state — no conflicting greens overlap (TOC: valid configuration set).

**EMERGENCY_OVERRIDE** preempts the cycle; after clearance the FSM returns through ALL_RED.
""")

st.markdown("## Queue Management")

st.markdown("""
- Each lane maintains an independent **FIFO queue** of `Vehicle` objects.
- **Stop-line enforcement** at position 82 with **9-unit spacing** between vehicles.
- Vehicles update each tick: `STOPPED` at red, `MOVING`/`CROSSING` on green.
- Emergency vehicles spawn with higher speed and move during `EMERGENCY_OVERRIDE`.
- Accident scenario blocks a lane — cars queue behind the stop line.
""")

st.markdown("## Adaptive Timing Algorithm")

st.markdown("""
Green duration (5–25 seconds) is computed from:
1. **Queue ratio** — dominant axis gets longer green.
2. **Max wait time** — lanes waiting >15s trigger extension.
3. **Scenario speed factor** — rain/school zone reduces effective throughput.

Green phases can **extend in-place** if queue pressure remains high before timer expiry.
""")

st.markdown("## Technologies")

st.markdown("""
- **Python 3** — backend logic
- **Streamlit** — multipage UI, session state, autorefresh
- **Plotly** — analytics charts
- **Graphviz** — FSM state diagram
- **HTML/CSS** — intersection rendering (iframe component)
""")

st.markdown("## Project Structure")

st.code("""
TrafficOS/
├── app.py                      # Home / overview
├── core/
│   ├── simulation_engine.py    # Main orchestrator
│   ├── fsm_engine.py           # FSM + transition table
│   ├── queue_manager.py        # Lane queues
│   ├── vehicle.py              # Vehicle model
│   ├── adaptive_timing.py      # Green duration logic
│   ├── emergency.py            # Preemption rules
│   └── analytics.py            # Metrics engine
├── components/
│   └── intersection_view.py    # Road renderer
├── pages/
│   ├── 3_Traffic_Simulation.py
│   ├── 2_FSM_Visualizer.py
│   ├── 4_Analytics_Dashboard.py
│   ├── 6_Scenario_Testing.py
│   └── 7_Architecture.py
└── utils/
    └── scenarios.py            # Traffic profiles
""", language="text")

st.markdown("## Run")

st.code("streamlit run app.py", language="bash")
