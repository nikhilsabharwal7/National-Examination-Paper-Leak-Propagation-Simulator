import plotly.graph_objects as go
from typing import List, Dict


def render_timeline_chart(history: List[Dict[str, int]]):
    hours = list(range(len(history)))
    values = {
        "Unaware": [h.get("Unaware", 0) for h in history],
        "Possesses Leak": [h.get("Possesses Leak", 0) for h in history],
        "Sharing": [h.get("Sharing", 0) for h in history],
        "Silent": [h.get("Silent", 0) for h in history],
        "Caught": [h.get("Caught", 0) for h in history],
    }
    fig = go.Figure()
    for label, data in values.items():
        fig.add_trace(
            go.Scatter(
                x=hours,
                y=data,
                mode="lines+markers",
                name=label,
            )
        )
    fig.update_layout(
        title="Propagation timeline",
        paper_bgcolor="#020409",
        plot_bgcolor="#020409",
        font=dict(color="#e2e8f0"),
        xaxis_title="Hour",
        yaxis_title="Agent count",
        legend_title="Compartment",
        margin=dict(l=40, r=20, t=40, b=30),
    )
    return fig
