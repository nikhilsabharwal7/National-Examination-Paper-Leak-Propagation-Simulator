import random
from typing import List, Dict, Optional
import pandas as pd
import networkx as nx
from agents.core import Student, CoachingCenter, TelegramChannel, Broker, PoliceAdmin, Agent
from utils.geography import build_geopandas_nodes
from utils.constants import STATES, CHANNEL_LAYERS
from data.india_hubs import HUB_NODES, STATE_CENTROIDS
from analytics.export import build_history_csv
from utils.interventions import InterventionManager

STATE_ORDER = ["Unaware", "Possesses Leak", "Sharing", "Silent", "Caught"]

class LeakPropagationSimulation:
    def __init__(
        self,
        origins: List[str],
        horizon: int = 28,
        num_agents: int = 320,
        intervention: Optional[InterventionManager] = None,
        scenario: str = "Baseline scenario",
    ):
        self.origins = origins
        self.horizon = horizon
        self.num_agents = num_agents
        self.intervention = intervention or InterventionManager()
        self.scenario = scenario
        self.agents: Dict[str, Agent] = {}
        self.layers: Dict[str, nx.Graph] = {}
        self.history: List[Dict[str, int]] = []
        self.timeline: List[Dict[str, Agent]] = []
        self.geo_df = None
        self.graph = nx.Graph()

    def prepare(self) -> None:
        self._build_agents()
        self._build_layers()
        self._seed_origins()
        self.geo_df = build_geopandas_nodes(self.agents)

    def _build_agents(self) -> None:
        for label, meta in HUB_NODES.items():
            self.agents[f"hub_{label}"] = CoachingCenter(
                id=f"hub_{label}",
                type="Coaching Center",
                state="Possesses Leak" if label in self.origins else "Unaware",
                trust_score=0.72,
                forwarding_tendency=0.85,
                influence=0.94,
                risk_appetite=0.84,
                connectivity=0.96,
                leak_probability=0.92,
                lat=meta["lat"],
                lon=meta["lon"],
                metadata={"region": meta["state"], "hub": True},
            )
        for i in range(self.num_agents):
            region = random.choice(list(STATE_CENTROIDS.keys()))
            centroid = STATE_CENTROIDS[region]
            agent_type = random.choices(
                [Student, CoachingCenter, TelegramChannel, Broker, PoliceAdmin],
                weights=[45, 15, 20, 12, 8],
                k=1,
            )[0]
            trust = random.uniform(0.12, 0.92)
            self.agents[f"agent_{i}"] = agent_type(
                id=f"agent_{i}",
                type=agent_type.__name__,
                state="Unaware",
                trust_score=trust,
                forwarding_tendency=random.uniform(0.05, 0.9),
                influence=random.uniform(0.12, 0.9),
                risk_appetite=random.uniform(0.1, 0.85),
                connectivity=random.uniform(0.2, 0.9),
                leak_probability=random.uniform(0.05, 0.85),
                lat=centroid["lat"] + random.uniform(-1.8, 1.8),
                lon=centroid["lon"] + random.uniform(-2.5, 2.5),
                metadata={"region": region},
            )

    def _build_layers(self) -> None:
        self.layers = {}
        for layer_name in CHANNEL_LAYERS:
            graph = nx.Graph(name=layer_name)
            graph.add_nodes_from(self.agents.keys())
            if layer_name == "physical":
                self._attach_physical_links(graph)
            elif layer_name == "coaching":
                self._attach_coaching_links(graph)
            elif layer_name == "telegram":
                self._attach_digital_links(graph)
            elif layer_name == "trust":
                self._attach_trust_links(graph)
            elif layer_name == "travel":
                self._attach_travel_links(graph)
            self.layers[layer_name] = graph
            self.graph = nx.compose(self.graph, graph)

    def _attach_physical_links(self, graph: nx.Graph) -> None:
        for src_id, source in self.agents.items():
            neighbors = random.sample(list(self.agents.keys()), k=min(8, len(self.agents)))
            for target_id in neighbors:
                if src_id == target_id:
                    continue
                target = self.agents[target_id]
                weight = 0.7 * (source.connectivity + target.connectivity) / 2
                graph.add_edge(src_id, target_id, weight=weight)

    def _attach_coaching_links(self, graph: nx.Graph) -> None:
        hubs = [a.id for a in self.agents.values() if a.type == "CoachingCenter"]
        for agent_id, agent in self.agents.items():
            if agent_id not in hubs:
                coach = random.choice(hubs)
                graph.add_edge(agent_id, coach, weight=(agent.forwarding_tendency + self.agents[coach].influence) / 2)

    def _attach_digital_links(self, graph: nx.Graph) -> None:
        for agent_id, agent in self.agents.items():
            outbound = random.sample(list(self.agents.keys()), k=min(12, len(self.agents)))
            for target_id in outbound:
                if agent_id == target_id:
                    continue
                target = self.agents[target_id]
                score = 0.5 * (agent.trust_score + target.trust_score) * agent.forwarding_tendency
                graph.add_edge(agent_id, target_id, weight=score)

    def _attach_trust_links(self, graph: nx.Graph) -> None:
        for agent_id, agent in self.agents.items():
            connection_count = int(agent.connectivity * 5) + 1
            candidates = random.sample(list(self.agents.keys()), k=min(connection_count, len(self.agents)))
            for target_id in candidates:
                if agent_id == target_id:
                    continue
                target = self.agents[target_id]
                graph.add_edge(agent_id, target_id, weight=(agent.trust_score + target.trust_score) / 2)

    def _attach_travel_links(self, graph: nx.Graph) -> None:
        agent_items = list(self.agents.items())
        for src in self.agents.values():
            if src.metadata.get("region") in ["Delhi", "Maharashtra", "Karnataka", "Tamil Nadu"]:
                for target_id, target in random.sample(agent_items, k=min(6, len(agent_items))):
                    if src.id == target_id:
                        continue
                    graph.add_edge(src.id, target_id, weight=0.8)

    def _seed_origins(self) -> None:
        for origin in self.origins:
            node = self.agents.get(f"hub_{origin}")
            if node:
                node.state = "Possesses Leak"
                node.metadata["seed"] = True

    def run(self) -> None:
        self.history = []
        self.timeline = []
        for day in range(self.horizon):
            state_counts = {key: 0 for key in STATE_ORDER}
            for agent in self.agents.values():
                self._advance_agent(agent)
                state_counts[agent.state] += 1
            self.timeline.append({agent.id: agent for agent in self.agents.values()})
            self.history.append(state_counts)
            if self.intervention and day == int(self.horizon / 3):
                self.intervention.apply(self)

    def _advance_agent(self, agent: Agent) -> None:
        if agent.state == "Unaware":
            self._attempt_infection(agent)
        elif agent.state == "Possesses Leak":
            if agent.should_forward() and random.random() < agent.leak_probability:
                agent.state = "Sharing"
        elif agent.state == "Sharing":
            if random.random() < 0.3:
                agent.state = "Silent"
        elif agent.state == "Silent" and random.random() < 0.2:
            agent.state = "Caught"

    def _attempt_infection(self, agent: Agent) -> None:
        for layer, graph in self.layers.items():
            neighbors = graph[agent.id]
            for neighbor_id in neighbors:
                neighbor = self.agents[neighbor_id]
                if neighbor.state in ["Possesses Leak", "Sharing"] and random.random() < neighbor.transmission_risk(agent, layer):
                    agent.state = "Possesses Leak"
                    return

    def export_history_csv(self) -> str:
        return build_history_csv(self.history, self.scenario)

    def get_state_distribution(self, day: int) -> Dict[str, int]:
        if 0 <= day < len(self.history):
            return self.history[day]
        return {key: 0 for key in STATE_ORDER}

    def get_geo_spread(self, day: int):
        return self.get_state_distribution(day)
