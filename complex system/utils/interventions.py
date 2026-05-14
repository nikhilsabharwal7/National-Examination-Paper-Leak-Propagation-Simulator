from __future__ import annotations
from typing import List
import random


class InterventionManager:
    def __init__(
        self,
        internet_shutdown: List[str] = None,
        arrest_types: List[str] = None,
        isolate_bridges: bool = False,
        delay_exam: bool = False,
        randomize_papers: bool = False,
        block_channels: bool = False,
    ):
        self.internet_shutdown = internet_shutdown or []
        self.arrest_types = arrest_types or []
        self.isolate_bridges = isolate_bridges
        self.delay_exam = delay_exam
        self.randomize_papers = randomize_papers
        self.block_channels = block_channels

    def apply(self, simulation: LeakPropagationSimulation) -> None:
        self._shut_internet(simulation)
        self._arrest_high_risk_nodes(simulation)
        self._isolate_bridges(simulation)
        self._mute_channels(simulation)
        if self.randomize_papers:
            self._reduce_leak_probability(simulation)

    def _shut_internet(self, simulation: LeakPropagationSimulation) -> None:
        for agent in simulation.agents.values():
            if agent.metadata.get("region") in self.internet_shutdown:
                agent.forwarding_tendency *= 0.4
                agent.connectivity *= 0.6

    def _arrest_high_risk_nodes(self, simulation: LeakPropagationSimulation) -> None:
        for agent in simulation.agents.values():
            if agent.type in self.arrest_types and agent.state in ["Sharing", "Possesses Leak"]:
                if random.random() < 0.65:
                    agent.state = "Caught"
                    agent.forwarding_tendency = 0.05
                    agent.connectivity = 0.05

    def _isolate_bridges(self, simulation: LeakPropagationSimulation) -> None:
        if not self.isolate_bridges:
            return
        for layer, graph in simulation.layers.items():
            betweenness = __import__("networkx").algorithms.centrality.betweenness_centrality(graph)
            for node_id, score in betweenness.items():
                if score > 0.04 and random.random() < 0.4:
                    neighbors = list(graph.neighbors(node_id))
                    for neighbor in neighbors[:2]:
                        if graph.has_edge(node_id, neighbor):
                            graph.remove_edge(node_id, neighbor)

    def _mute_channels(self, simulation: LeakPropagationSimulation) -> None:
        if not self.block_channels:
            return
        for agent in simulation.agents.values():
            if agent.type == "TelegramChannel" and agent.state in ["Possesses Leak", "Sharing"]:
                if random.random() < 0.7:
                    agent.state = "Silent"
                    agent.forwarding_tendency *= 0.3

    def _reduce_leak_probability(self, simulation: LeakPropagationSimulation) -> None:
        for agent in simulation.agents.values():
            agent.leak_probability *= 0.75
