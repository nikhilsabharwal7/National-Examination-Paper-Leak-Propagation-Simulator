import numpy as np
import networkx as nx
from typing import Any, Dict
from simulation.engine import LeakPropagationSimulation


def compute_metrics(simulation: LeakPropagationSimulation) -> Dict[str, Any]:
    history = simulation.history
    current = history[-1] if history else {k: 0 for k in ["Active Spreaders", "Possesses Leak", "Sharing", "Silent"]}
    active_spreaders = current.get("Sharing", 0) + current.get("Possesses Leak", 0)
    estimated_exposure = sum(current.values())
    r0 = _estimate_r0(simulation)
    velocity = _estimate_velocity(simulation)
    clustering = _global_clustering(simulation)
    centrality = _degree_centralization(simulation)
    return {
        "active_spreaders": active_spreaders,
        "estimated_exposure": estimated_exposure,
        "r0": r0,
        "propagation_velocity": velocity,
        "clustering_coefficient": clustering,
        "degree_centrality": centrality,
    }


def format_state_breakdown(state_counts: Dict[str, int]):
    return {
        "State": list(state_counts.keys()),
        "Count": list(state_counts.values()),
    }


def _estimate_r0(simulation: LeakPropagationSimulation) -> float:
    if len(simulation.history) < 2:
        return 0.0
    new_cases = simulation.history[-1].get("Possesses Leak", 0) + simulation.history[-1].get("Sharing", 0)
    previous = simulation.history[-2].get("Possesses Leak", 0) + simulation.history[-2].get("Sharing", 0)
    if previous <= 0:
        return float(new_cases)
    return min(5.0, new_cases / previous)


def _estimate_velocity(simulation: LeakPropagationSimulation) -> float:
    """Estimate propagation rate (cases per hour)."""
    infections = [h.get("Possesses Leak", 0) + h.get("Sharing", 0) for h in simulation.history]
    if len(infections) < 2:
        return 0.0
    return float(infections[-1] - infections[0]) / max(1, len(infections) - 1)


def _global_clustering(simulation: LeakPropagationSimulation) -> float:
    if simulation.graph.number_of_nodes() == 0:
        return 0.0
    return nx.average_clustering(simulation.graph)


def _degree_centralization(simulation: LeakPropagationSimulation) -> float:
    if simulation.graph.number_of_nodes() == 0:
        return 0.0
    degrees = np.array([d for _, d in simulation.graph.degree()])
    return float(np.std(degrees) / (np.mean(degrees) + 1e-6))
