import time
import streamlit as st
from streamlit.runtime.scriptrunner.script_runner import RerunException, RerunData
from simulation.engine import LeakPropagationSimulation
from visualization.maps import render_india_dashboard, render_network_summary
from analytics.metrics import compute_metrics, format_state_breakdown
from utils.interventions import InterventionManager
from data.india_hubs import HUB_NODES, STATE_CENTROIDS
from data.exam_profiles import EXAM_PROFILES

st.set_page_config(
    page_title="National Examination Paper Leak Propagation Simulator",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .css-1d391kg {background-color: #0d1117;}
    .css-9s5bis {color: #c9d1d9;}
    .stApp {
        background: linear-gradient(145deg, #020409, #111827);
        color: #e6edf3;
    }
    .stButton>button {
        background-color: #0f172a; color: #ffffff;
        border: 1px solid #334155;
    }
    .stSlider>div>div>input {
        color: #ffffff;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("National Examination Paper Leak Propagation Simulator")
st.markdown(
    "A complex systems intelligence dashboard modeling leak propagation across India's educational networks."
)

exam_type = st.sidebar.selectbox(
    "Select major exam",
    options=list(EXAM_PROFILES.keys()),
    index=0,
    help="Choose a representative exam profile to auto-populate model parameters.",
)
exam_profile = EXAM_PROFILES[exam_type]

with st.sidebar.expander("Exam profile settings", expanded=True):
    st.markdown(f"**{exam_type}** profile applied")
    st.write("Auto-selected defaults are based on exam footprint, hub density, and leak exposure patterns.")
    st.write(f"*Scenario:* {exam_profile['scenario_name']}")
    st.write(f"*Primary hubs:* {', '.join(exam_profile['seed_nodes'])}")
    st.write(f"*Time window:* {exam_profile['time_horizon']} hours")
    st.write(f"*Expected network size:* {exam_profile['num_agents']} major agents")

with st.sidebar.expander("Simulation Settings", expanded=True):
    seed_nodes = st.multiselect(
        "Leak origin hubs",
        options=list(HUB_NODES.keys()),
        default=exam_profile["seed_nodes"],
        help="Select the outbreak origin centers for the leak.",
    )
    time_horizon = st.slider(
        "Simulation timeline (hours)",
        12,
        240,
        exam_profile["time_horizon"],
    )
    num_agents = st.slider(
        "Number of major agents",
        100,
        650,
        exam_profile["num_agents"],
        step=10,
    )
    stratified_mode = st.checkbox("Enable Monte Carlo & multi-scenario mode", value=False)
    scenario_name = st.text_input("Scenario name", value=exam_profile["scenario_name"])

with st.sidebar.expander("Intervention Engine", expanded=False):
    shut_internet = st.multiselect(
        "Shut internet in regions",
        options=list(STATE_CENTROIDS.keys()),
        default=exam_profile["internet_shutdown"],
    )
    arrest_targets = st.multiselect(
        "Arrest / quarantine high-risk nodes",
        options=["Broker", "Telegram Channel", "Coaching Center"],
        default=exam_profile["arrest_targets"],
    )
    remove_bridges = st.checkbox("Isolate bridge communities", value=exam_profile["remove_bridges"])
    delay_exam = st.checkbox("Delay exam schedule", value=exam_profile["delay_exam"])
    randomize_papers = st.checkbox("Randomize question papers", value=exam_profile["randomize_papers"])
    block_channels = st.checkbox("Block suspicious Telegram channels", value=exam_profile["block_channels"])

if "simulation" not in st.session_state:
    st.session_state.simulation = None
    st.session_state.timeline_position = 0
    st.session_state.playing = False

if st.button("Initialize simulation"):
    intervention = InterventionManager(
        internet_shutdown=shut_internet,
        arrest_types=arrest_targets,
        isolate_bridges=remove_bridges,
        delay_exam=delay_exam,
        randomize_papers=randomize_papers,
        block_channels=block_channels,
    )
    st.session_state.simulation = LeakPropagationSimulation(
        origins=seed_nodes,
        horizon=time_horizon,
        num_agents=num_agents,
        intervention=intervention,
        scenario=scenario_name,
    )
    st.session_state.simulation.prepare()
    st.session_state.timeline_position = 0

if st.session_state.simulation is not None:
    simulation: LeakPropagationSimulation = st.session_state.simulation
    if st.button("Run propagation"):
        simulation.run()
        st.session_state.timeline_position = simulation.horizon - 1

    if simulation.history:
        st.subheader("Analytics Dashboard")
        metrics = compute_metrics(simulation)
        col1, col2, col3 = st.columns(3)
        col1.metric("Active Spreaders", metrics["active_spreaders"])
        col1.metric("Total Contacts at risk", metrics["estimated_exposure"])
        col2.metric("Estimated R0", f"{metrics['r0']:.2f}")
        col2.metric("Propagation velocity", f"{metrics['propagation_velocity']:.2f} cases/hour")
        col3.metric("Cluster coefficient", f"{metrics['clustering_coefficient']:.3f}")
        col3.metric("Centralization index", f"{metrics['degree_centrality']:.3f}")

        st.markdown("---")
        replay_position = st.slider(
            "Timeline replay position",
            min_value=0,
            max_value=simulation.horizon - 1,
            value=st.session_state.timeline_position,
            help="Scrub through simulated hours and watch geographic propagation.",
        )
        playback_speed = st.select_slider(
            "Playback speed",
            options=[0.25, 0.5, 0.75, 1.0, 1.5, 2.0],
            value=0.75,
            format_func=lambda x: f"{x}s/hour",
        )
        if st.button("Play live timeline"):
            st.session_state.playing = True
        if st.button("Pause live timeline"):
            st.session_state.playing = False

        if st.session_state.playing:
            if st.session_state.timeline_position < simulation.horizon - 1:
                st.session_state.timeline_position += 1
                time.sleep(playback_speed)
                raise RerunException(RerunData())
            else:
                st.session_state.playing = False

        st.session_state.timeline_position = replay_position
        slice_state = simulation.history[st.session_state.timeline_position]

        state_breakdown = format_state_breakdown(slice_state)
        st.dataframe(state_breakdown, use_container_width=True)

        st.plotly_chart(
            render_india_dashboard(slice_state, simulation),
            use_container_width=True,
        )
        st.plotly_chart(
            render_network_summary(simulation),
            use_container_width=True,
        )

        st.subheader("Scenario Control")
        st.write(f"**{simulation.scenario}** — {simulation.horizon} hour model")
        if st.button("Export analytics CSV"):
            csv = simulation.export_history_csv()
            st.download_button("Download CSV", csv, file_name="leak_simulation_analysis.csv")

else:
    st.warning("Initialize the simulation first by selecting origins and clicking the button in the sidebar.")
