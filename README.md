# TrafficOS

**Smart Traffic Management System** — a four-way intersection simulator that models how an intelligent traffic controller operates using **Theory of Computation (TOC)**, **Finite State Machines (FSM)**, **queue-based vehicle logic**, **adaptive signal timing**, and **emergency vehicle preemption**.

Built as a portfolio / interview project to demonstrate backend system design, state machines, and real-time simulation — not just UI animation.

---

## Table of Contents

1. [What Is This Project?](#what-is-this-project)
2. [Key Features](#key-features)
3. [Tech Stack](#tech-stack)
4. [Quick Start](#quick-start)
5. [Project Structure](#project-structure)
6. [System Architecture](#system-architecture)
7. [How the Simulation Works](#how-the-simulation-works)
8. [FSM — Theory of Computation](#fsm--theory-of-computation)
9. [Vehicle Queue System](#vehicle-queue-system)
10. [Adaptive Signal Timing](#adaptive-signal-timing)
11. [Emergency Preemption](#emergency-preemption)
12. [Traffic Scenarios](#traffic-scenarios)
13. [Application Pages](#application-pages)
14. [Configuration Reference](#configuration-reference)
15. [Session State & Data Flow](#session-state--data-flow)
16. [Troubleshooting](#troubleshooting)
17. [Resume / Interview Talking Points](#resume--interview-talking-points)
18. [Project Evolution (Timeline)](#project-evolution-timeline)
19. [Future Improvements](#future-improvements)

---

## What Is This Project?

TrafficOS simulates a **smart-city traffic intersection** with four approaches (North, South, East, West). A software controller decides when each direction gets a green signal, how long greens last, and when to interrupt normal operation for emergency vehicles.

**What makes it different from a simple animation:**

| Simple animation | TrafficOS |
|------------------|-----------|
| Random car counts | Real per-lane **vehicle queues** with positions |
| Fixed timer | **Adaptive green duration** from queue depth & wait time |
| Static red/green toggle | **6-state FSM** with explicit transition table |
| No emergency logic | **Priority preemption** with cooldown & logging |
| One screen | **Multi-page app** — simulation, FSM viz, analytics, scenarios |

**Entry point:** `app.py`  
**Run command:** `streamlit run app.py`  
**Local URL:** [http://localhost:8501](http://localhost:8501)

---

## Key Features

- **6-state FSM** — `NS_GREEN`, `NS_YELLOW`, `ALL_RED`, `EW_GREEN`, `EW_YELLOW`, `EMERGENCY_OVERRIDE`
- **Explicit transition table** — `(state, event) → next_state` (TOC concept)
- **ALL_RED clearance** — safety interval between conflicting greens
- **Queue-based vehicles** — spawn → queue → stop at red → move on green → cross → exit
- **Stop-line enforcement** — vehicles stack with fixed spacing (no overlap)
- **Adaptive timing** — green duration 5–25 seconds based on congestion
- **Emergency override** — ambulance / fire truck / police preemption
- **Scenario engine** — rush hour, rain, accident, school zone, night traffic
- **Analytics** — congestion trends, wait times, throughput, signal efficiency
- **Multi-intersection coordination** — green-wave sync between two intersections
- **Dark modern UI** — Streamlit + HTML/CSS intersection renderer

---

## Tech Stack

| Layer | Technology | Purpose |
|-------|------------|---------|
| Language | Python 3.10+ | Backend logic |
| UI framework | Streamlit 1.57 | Multipage web app |
| Charts | Plotly | Analytics dashboards |
| FSM diagram | Graphviz | State visualization |
| Live refresh | streamlit-autorefresh | ~1s simulation ticks |
| Intersection graphics | HTML/CSS (iframe) | Road, signals, vehicles |
| Theming | `.streamlit/config.toml` + `styles/theme.py` | Dark theme |

**Main dependencies** (see `requirements.txt`):

```
streamlit
streamlit-autorefresh
plotly
graphviz
pandas
```

---

## Quick Start

### Prerequisites

- Python 3.10 or newer
- Windows / macOS / Linux

### 1. Clone or open the project

```powershell
cd D:\TrafficOS
```

### 2. Create and activate virtual environment (first time only)

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1        # Windows PowerShell
# source venv/bin/activate           # macOS / Linux
```

### 3. Install dependencies (first time only)

```powershell
pip install -r requirements.txt
```

> **Note:** Graphviz must be installed on your system for the FSM Visualizer page.  
> Windows: download from [https://graphviz.org/download/](https://graphviz.org/download/) and add to PATH.

### 4. Run the application

```powershell
streamlit run app.py
```

### 5. Open in browser

```
http://localhost:8501
```

Stop the server with `Ctrl+C` in the terminal.

---

## Project Structure

```
TrafficOS/
│
├── app.py                          # Home page (entry point for Streamlit)
├── requirements.txt                # Python dependencies
├── README.md                       # This file
│
├── .streamlit/
│   └── config.toml                 # Dark theme colors
│
├── core/                           # BACKEND — all business logic lives here
│   ├── simulation_engine.py        # ★ Main orchestrator (start here to understand flow)
│   ├── fsm_engine.py               # Traffic light state machine + transition table
│   ├── queue_manager.py            # Per-lane vehicle queues
│   ├── vehicle.py                  # Vehicle dataclass + lifecycle states
│   ├── adaptive_timing.py          # Green duration algorithm
│   ├── emergency.py                # Preemption rules + lane-axis mapping
│   ├── analytics.py                # Metrics, history, KPIs
│   ├── coordinator.py              # Multi-intersection green-wave sync
│   └── config.py                   # Constants (timings, spacing, thresholds)
│
├── components/
│   └── intersection_view.py        # Renders road + signals + vehicles (HTML/CSS)
│
├── pages/                          # Streamlit multipage routes (sidebar navigation)
│   ├── 1_Dashboard.py              # Quick overview metrics
│   ├── 2_FSM_Visualizer.py         # State diagram + TOC explanation
│   ├── 3_Traffic_Simulation.py     # ★ Main live simulation + control panel
│   ├── 4_Analytics_Dashboard.py    # Charts and KPIs
│   ├── 5_Multi_Intersection.py     # Two coordinated intersections
│   ├── 6_Scenario_Testing.py       # Rush hour, rain, accident, etc.
│   └── 7_Architecture.py           # In-app architecture docs
│
├── utils/
│   ├── scenarios.py                # Scenario profiles (spawn rates, speed, blocked lanes)
│   ├── traffic_patterns.py         # Legacy time-of-day patterns (used by multi-int page)
│   └── mock_data.py                # Facade for pattern-based random counts
│
└── styles/
    └── theme.py                    # Custom CSS injection
```

**Important:** Streamlit page filenames use a number prefix (e.g. `3_Traffic_Simulation.py`). The number controls sidebar order. The URL pathname is derived from the name after the number — **never create two pages with the same name** (e.g. two `*_Multi_Intersection.py` files will crash the app).

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     STREAMLIT UI (pages/)                        │
│  Live Simulation │ FSM Viz │ Analytics │ Scenarios │ Architecture│
└────────────────────────────┬────────────────────────────────────┘
                             │ st.session_state.sim
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                   SimulationEngine (orchestrator)                │
│                         tick() each ~1 second                    │
└───┬─────────────┬──────────────┬──────────────┬─────────────────┘
    │             │              │              │
    ▼             ▼              ▼              ▼
┌────────┐  ┌───────────┐  ┌──────────┐  ┌─────────────┐
│Traffic │  │QueueManager│  │Analytics │  │  Scenario   │
│  FSM   │  │ (4 lanes)  │  │  Engine  │  │  Profiles   │
└────────┘  └───────────┘  └──────────┘  └─────────────┘
    │             │
    │             ▼
    │       ┌──────────┐
    │       │ Vehicle  │  spawn → queue → stop → move → exit
    │       └──────────┘
    ▼
 movement permissions → which lanes may advance this tick
```

### Central class: `SimulationEngine`

Located in `core/simulation_engine.py`. Every simulation page uses **one shared instance**:

```python
st.session_state.sim = SimulationEngine()
```

Each tick (`sim.tick(delta_sec=1.0)`) runs in order:

1. **Spawn** — try adding vehicles per lane using scenario spawn rates
2. **FSM update** — adaptive timings + state transitions
3. **Queue update** — move or stop vehicles based on signal permissions
4. **Analytics record** — store metrics for dashboards

Then the UI calls `sim.get_snapshot()` for all display data.

---

## How the Simulation Works

### One tick (1 second of simulated time)

```
1. Scenario profile defines spawn rates & speed factor
2. QueueManager.try_spawn_random() — probabilistic vehicle arrival per lane
3. QueueManager.get_lane_stats() — count + max wait per lane
4. TrafficFSM.update(lane_stats) — maybe change signal state
5. TrafficFSM.get_movement_permissions() — {North: True/False, ...}
6. QueueManager.update(permissions) — advance or stop each vehicle
7. AnalyticsEngine.record(...) — log history for charts
8. UI reads snapshot → draw_intersection(vehicles, signal_state, ...)
```

### What you see on screen

- **Left:** HTML intersection — roads, 4 signal bulbs, vehicles at queue positions, stop lines
- **Right (control panel):** FSM state, timer, adaptive green times, congestion, emergency dispatch

---

## FSM — Theory of Computation

The traffic controller is modeled as a **deterministic finite state machine (DFM)**.

### States (6 total)

| State | Meaning |
|-------|---------|
| `NS_GREEN` | North and South may proceed |
| `NS_YELLOW` | North-South yellow clearance |
| `ALL_RED` | All directions red (safety gap) |
| `EW_GREEN` | East and West may proceed |
| `EW_YELLOW` | East-West yellow clearance |
| `EMERGENCY_OVERRIDE` | Emergency preemption active |

### Normal cycle

```
NS_GREEN → NS_YELLOW → ALL_RED → EW_GREEN → EW_YELLOW → ALL_RED → (repeat)
```

### Emergency interrupt

```
(any state) + EMERGENCY_REQUEST → EMERGENCY_OVERRIDE → ALL_RED → resume cycle
```

### Transition table (TOC)

Defined explicitly in `core/fsm_engine.py` as `TRANSITION_TABLE`:

```python
(from_state, event) → to_state

Examples:
("NS_GREEN", "TIMER_EXPIRED")      → "NS_YELLOW"
("NS_YELLOW", "TIMER_EXPIRED")     → "ALL_RED"
("ALL_RED", "TIMER_EXPIRED_NS_DONE") → "EW_GREEN"
(*, "EMERGENCY_REQUEST")           → "EMERGENCY_OVERRIDE"
```

### Input alphabet (events)

| Event | Trigger |
|-------|---------|
| `TIMER_EXPIRED` | Phase duration elapsed |
| `TIMER_EXPIRED_NS_DONE` | ALL_RED after NS phase complete |
| `TIMER_EXPIRED_EW_DONE` | ALL_RED after EW phase complete |
| `EMERGENCY_REQUEST` | Ambulance / fire / police dispatch |

### Why ALL_RED matters

Real intersections never switch directly from one green to a conflicting green. `ALL_RED` is the **clearance state** — a valid configuration where no movement conflicts exist. This is a core TOC / safety invariant.

### Green extension (adaptive behavior)

If queue pressure remains high when a green phase is about to end (within 2 seconds of expiry), the FSM **extends** that green by +2 seconds (capped at 30s). See `TrafficFSM._should_extend_green()` in `fsm_engine.py`.

---

## Vehicle Queue System

Each lane (North, South, East, West) has an independent **FIFO queue** managed by `QueueManager` in `core/queue_manager.py`.

### Vehicle attributes (`core/vehicle.py`)

| Field | Description |
|-------|-------------|
| `id` | Unique identifier |
| `lane` | North / South / East / West |
| `direction` | north / south / east / west |
| `position` | 0 = far from intersection, 82 = stop line, 100+ = crossing |
| `speed` | Movement rate (reduced in rain/school scenarios) |
| `wait_time` | Seconds spent stopped at red |
| `state` | Lifecycle state (see below) |
| `vehicle_type` | car / ambulance / fire_truck / police |

### Lifecycle

```
SPAWNED → QUEUED → STOPPED (at red) → MOVING → CROSSING → EXITED
```

### Stop-line & spacing

| Constant | Value | File |
|----------|-------|------|
| Stop line position | 82 | `core/config.py` |
| Vehicle spacing | 9 units | `core/config.py` |
| Max vehicles per lane | 12 | `core/config.py` |

Vehicles stack behind the stop line with 9-unit gaps — they cannot overlap.

### Emergency vehicles in queues

- Spawned when you click **Dispatch** on the simulation page
- Higher speed (`EMERGENCY_SPEED = 22`)
- Move during `EMERGENCY_OVERRIDE` even if other traffic is stopped
- Visually marked with gold border + ambulance icon in the renderer

---

## Adaptive Signal Timing

Implemented in `core/adaptive_timing.py`.

Green duration is recalculated every tick for **NS_GREEN** and **EW_GREEN** phases.

### Formula (simplified)

```
base = 10 seconds

+ queue ratio bonus   (dominant axis gets +4 to +8 sec)
+ wait time bonus     (>15s wait → +3, >25s → +6)
- underloaded penalty (axis with fewer cars → -3)

clamp to [MIN_GREEN_TIME, MAX_GREEN_TIME] = [5, 25]
adjust for scenario speed_factor (rain slows effective throughput)
```

### Congestion levels

| Total vehicles in system | Level |
|--------------------------|-------|
| < 40 | Normal |
| 40–69 | Moderate |
| ≥ 70 | Critical |

Thresholds in `core/config.py`: `CONGESTION_WARNING = 40`, `CONGESTION_CRITICAL = 70`.

---

## Emergency Preemption

Implemented across `core/emergency.py` and `core/fsm_engine.py`.

### Priority order

| Vehicle | Priority |
|---------|----------|
| Ambulance | 3 (highest) |
| Fire Truck | 2 |
| Police | 2 |
| Generic Emergency | 1 |

Higher priority can **preempt** an active lower-priority emergency.

### Flow when dispatched

1. User clicks **Dispatch** → `SimulationEngine.dispatch_emergency(lane, type)`
2. FSM transitions to `EMERGENCY_OVERRIDE` (timer reset)
3. Emergency vehicle spawned in that lane's queue
4. Movement permissions granted for emergency axis
5. After 12 seconds → `ALL_RED` → normal cycle resumes
6. 5-second cooldown before next override

### Logs

- `fsm.emergency_log` — recent activation/clear events
- `fsm.transition_log` — all FSM state changes (visible on FSM Visualizer page)

---

## Traffic Scenarios

Defined in `utils/scenarios.py`. Selected on **Live Simulation** and **Scenario Testing** pages.

| Scenario | Spawn pattern | Speed | Special |
|----------|---------------|-------|---------|
| **Normal** | Balanced ~22% per lane | 1.0× | Baseline |
| **Rush Hour** | Heavy North (55%), light South | 0.85× | Commute simulation |
| **Rain** | Elevated all lanes | 0.65× | Slower movement, longer queues |
| **Accident** | Low East, high West | 0.75× | **East lane blocked** |
| **School Zone** | North/South peaks | 0.55× | Reduced speeds |
| **Night Traffic** | Sparse (~8–10%) | 1.1× | Low volume |

Each scenario is a `ScenarioProfile` with:

- `spawn_rates` — probability of new vehicle per lane per tick
- `speed_factor` — multiplier on vehicle speed
- `blocked_lane` — optional lane where cars cannot spawn (accident)

---

## Application Pages

| # | Page | File | What to use it for |
|---|------|------|-------------------|
| — | **Home** | `app.py` | Project overview, feature list |
| 1 | **Dashboard** | `pages/1_Dashboard.py` | Quick metrics snapshot |
| 2 | **FSM Visualizer** | `pages/2_FSM_Visualizer.py` | State diagram, transition table, TOC concepts |
| 3 | **Live Simulation** | `pages/3_Traffic_Simulation.py` | **Main demo** — intersection + control panel |
| 4 | **Analytics Dashboard** | `pages/4_Analytics_Dashboard.py` | Congestion, wait time, emergency charts |
| 5 | **Multi-Intersection** | `pages/5_Multi_Intersection.py` | Two intersections with green-wave sync |
| 6 | **Scenario Testing** | `pages/6_Scenario_Testing.py` | Stress-test rush hour, rain, accident |
| 7 | **Architecture** | `pages/7_Architecture.py` | In-app technical documentation |

### Recommended demo flow (interviews / presentations)

1. Open **Live Simulation** → pick **Rush Hour** → watch North queue build
2. Observe **adaptive NS green** increase in control panel
3. **Dispatch Ambulance** on North → see `EMERGENCY_OVERRIDE`
4. Open **FSM Visualizer** → show transition table
5. Open **Analytics Dashboard** → show congestion trend after ~30 seconds
6. Open **Scenario Testing** → switch to **Accident** → show blocked East lane

---

## Configuration Reference

All tunable constants are in `core/config.py`:

```python
# Signal timings (seconds)
DEFAULT_GREEN_TIME = 10
MIN_GREEN_TIME = 5
MAX_GREEN_TIME = 25
DEFAULT_YELLOW_TIME = 3
ALL_RED_TIME = 2
EMERGENCY_GREEN_TIME = 12
EMERGENCY_COOLDOWN = 5

# Queue physics
STOP_LINE = 82
VEHICLE_SPACING = 9
MAX_VEHICLES_PER_LANE = 12
BASE_SPEED = 14.0
EMERGENCY_SPEED = 22.0

# Congestion thresholds
CONGESTION_WARNING = 40
CONGESTION_CRITICAL = 70

# Analytics
ANALYTICS_HISTORY_SIZE = 120   # rolling window samples
```

UI theme in `.streamlit/config.toml` — accent color `#00FFA3`, dark background `#0E1117`.

---

## Session State & Data Flow

Streamlit reruns the entire script on each interaction/refresh. Persistent state uses `st.session_state`:

| Key | Object | Shared by |
|-----|--------|-----------|
| `sim` | `SimulationEngine` | Dashboard, Simulation, Analytics, Scenarios, FSM Viz |
| `coordinator` | `MultiIntersectionCoordinator` | Multi-Intersection page only |

**This means:** navigating between Simulation and Analytics keeps the same FSM state, queue contents, and analytics history.

Auto-refresh (simulation pages):

```python
from streamlit_autorefresh import st_autorefresh
st_autorefresh(interval=1000, key="traffic_refresh")  # 1 second
```

Each refresh calls `sim.tick()` once ≈ 1 simulated second.

---

## Troubleshooting

### `streamlit run app.py` not found

```powershell
.\venv\Scripts\Activate.ps1
pip install streamlit
```

### Port already in use

```powershell
streamlit run app.py --server.port 8502
```

Then open `http://localhost:8502`

### Graphviz error on FSM Visualizer page

Install Graphviz system binary and ensure `dot` is on PATH:  
[https://graphviz.org/download/](https://graphviz.org/download/)

### `Multiple Pages specified with URL pathname X`

Two files in `pages/` resolve to the same URL (e.g. `5_Multi_Intersection.py` and `6_Multi_Intersection.py`). Delete or rename the duplicate.

### Blank / empty sidebar pages

Empty `.py` files in `pages/` still register as routes. Remove zero-byte placeholder files.

### Vehicles not moving

- Check FSM state — only NS lanes move during `NS_GREEN`, EW during `EW_GREEN`
- During `ALL_RED` and yellow phases, all vehicles stop
- Accident scenario blocks spawning on the blocked lane

### Analytics charts empty

Keep the page open for a few seconds or run **Live Simulation** first to populate `analytics.history`.

---

## Resume / Interview Talking Points

Use these when explaining the project:

1. **"I modeled the controller as a deterministic FSM with an explicit transition table — 6 states including ALL_RED clearance and EMERGENCY_OVERRIDE preemption."**

2. **"Vehicles follow a queue lifecycle with stop-line enforcement and spacing constraints, not random visual placement."**

3. **"Green duration adapts dynamically using queue depth and max wait time per axis — bounded between 5 and 25 seconds."**

4. **"Emergency vehicles trigger FSM preemption with priority scheduling, cooldown, and safe return through ALL_RED."**

5. **"Backend is modular — SimulationEngine orchestrates FSM, QueueManager, Analytics, and Scenario profiles; UI is a thin Streamlit layer."**

6. **"I implemented scenario-based traffic generation (rush hour, rain, accident) instead of uniform random values."**

---

## Project Evolution (Timeline)

Understanding how the project grew helps when revisiting after a long break:

| Phase | What was added |
|-------|----------------|
| **v1 — Visualization** | Streamlit app, static car rectangles, basic 4-state FSM (NS/EW green/yellow), random traffic counts |
| **v2 — Intelligence** | Emergency override, adaptive timing, analytics dashboard, multi-intersection coordination, traffic patterns |
| **v3 — Smart TMS (current)** | Queue-based vehicles with lifecycle, ALL_RED + EMERGENCY_OVERRIDE states, explicit transition table, SimulationEngine orchestrator, scenario testing, architecture docs |

**If you extend the project:** add features in `core/`, wire them through `SimulationEngine.tick()`, expose in a page — keep UI thin.

---

## Future Improvements

Ideas for next development phase:

- [ ] Persist analytics to CSV / SQLite for historical analysis
- [ ] Queued emergency request buffer (multiple pending overrides)
- [ ] Unit tests for FSM transition table and adaptive timing
- [ ] Deploy to Streamlit Community Cloud for a public URL
- [ ] REST API layer separating backend from Streamlit UI
- [ ] Pedestrian crossing phase as additional FSM state
- [ ] Machine learning traffic prediction (stretch goal)

---

## License

Personal / educational project. Use freely for portfolios, demos, and interviews.

---

## One-Line Summary

> **TrafficOS** is a modular Python traffic controller simulator using FSM state machines, queue-based vehicle physics, adaptive signal timing, and emergency preemption — presented through a Streamlit smart-city dashboard.

**Run it:** `streamlit run app.py` → [http://localhost:8501](http://localhost:8501)
