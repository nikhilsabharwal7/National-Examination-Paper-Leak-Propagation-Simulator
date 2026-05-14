# National Examination Paper Leak Propagation Simulator

A Streamlit-based intelligence dashboard modeling the spread of a leaked examination paper across India using complex systems, network science, epidemiology, and geospatial simulation.

## Features

- Interactive India map visualization with high-density educational hubs
- Multi-layer network model: physical, coaching, telegram, trust, travel
- Agent-based propagation with Students, Coaching Centers, Telegram Channels, Brokers, and Police/Admin nodes
- Stochastic SIR-inspired compartment model: Unaware, Possesses Leak, Sharing, Silent, Caught
- Intervention engine for internet shutdown, arrests, bridge isolation, exam delay, paper randomization, channel blocking
- Analytics dashboard with R0, clustering, velocity, centrality, and timeline replay

## Structure

- `app.py` — Streamlit dashboard
- `simulation/` — propagation engine and network construction
- `agents/` — agent class definitions
- `visualization/` — map and network visualizations
- `analytics/` — metrics and export support
- `utils/` — geography helpers and intervention logic
- `data/` — India hub and state centroid data

## Run

Install dependencies:

```bash
pip install -r requirements.txt
```

Then launch the dashboard:

```bash
streamlit run app.py
```
