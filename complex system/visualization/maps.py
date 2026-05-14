import networkx as nx
import plotly.graph_objects as go
from simulation.engine import LeakPropagationSimulation
from data.india_hubs import HUB_NODES
from typing import Dict


def render_india_dashboard(state_counts: Dict[str, int], simulation: LeakPropagationSimulation):
    nodes = []
    for agent in simulation.agents.values():
        nodes.append(
            {
                "lat": agent.lat,
                "lon": agent.lon,
                "state": agent.state,
                "type": agent.type,
                "opacity": 0.15 if agent.state == "Unaware" else 0.9,
                "size": 4 if agent.state == "Unaware" else 14,
            }
        )
    fig = go.Figure()
    fig.add_trace(
        go.Scattergeo(
            lon=[node["lon"] for node in nodes],
            lat=[node["lat"] for node in nodes],
            text=[f"{node['type']} - {node['state']}" for node in nodes],
            mode="markers",
            marker=dict(
                size=[node["size"] for node in nodes],
                color=[_status_to_color(node["state"]) for node in nodes],
                opacity=[node["opacity"] for node in nodes],
                line=dict(width=0.5, color="#111111"),
            ),
            hoverinfo="text",
        )
    )
    for label, meta in HUB_NODES.items():
        fig.add_trace(
            go.Scattergeo(
                lon=[meta["lon"]],
                lat=[meta["lat"]],
                text=[label],
                mode="markers+text",
                marker=dict(size=18, color="#ffb703", symbol="star"),
                textposition="top center",
                hoverinfo="text",
            )
        )
    fig.update_layout(
        geo=dict(
            scope="asia",
            projection_type="natural earth",
            showcountries=True,
            countrycolor="#8aacc8",
            showland=True,
            landcolor="#0f172a",
            lakecolor="#020409",
            bgcolor="#0d1117",
        ),
        margin=dict(l=0, r=0, t=20, b=0),
        paper_bgcolor="#020409",
        plot_bgcolor="#020409",
        title="India leak propagation map",
    )
    return fig


def _status_to_color(status: str) -> str:
    if status == "Possesses Leak":
        return "#f97316"
    if status == "Sharing":
        return "#ef4444"
    if status == "Silent":
        return "#60a5fa"
    if status == "Caught":
        return "#10b981"
    return "#94a3b8"


def render_network_summary(simulation: LeakPropagationSimulation):
    graph = simulation.graph
    node_x = []
    node_y = []
    node_color = []
    node_text = []
    pos = None
    try:
        pos = nx.spring_layout(graph, k=0.28, iterations=35)
    except Exception:
        pos = {node: (0, 0) for node in graph.nodes()}
    for node in graph.nodes():
        x, y = pos[node]
        node_x.append(x)
        node_y.append(y)
        agent = simulation.agents[node]
        node_color.append(_status_to_color(agent.state))
        node_text.append(f"{agent.id} ({agent.type})\n{agent.state}")
    edge_x = []
    edge_y = []
    for edge in graph.edges():
        x0, y0 = pos[edge[0]]
        x1, y1 = pos[edge[1]]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])
    fig = go.Figure(
        data=[
            go.Scatter(
                x=edge_x,
                y=edge_y,
                line=dict(width=0.5, color="#475569"),
                hoverinfo="none",
                mode="lines",
            ),
            go.Scatter(
                x=node_x,
                y=node_y,
                mode="markers",
                marker=dict(size=8, color=node_color, line_width=0.5),
                text=node_text,
                hoverinfo="text",
            ),
        ]
    )
    fig.update_layout(
        title="Multi-layer network summary",
        paper_bgcolor="#020409",
        plot_bgcolor="#020409",
        margin=dict(t=30, b=10, l=10, r=10),
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
    )
    return fig
