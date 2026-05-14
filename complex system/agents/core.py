import random
from dataclasses import dataclass, field
from typing import Dict, Any

@dataclass
class Agent:
    """Base class for nodes in the leak propagation model."""
    id: str
    type: str
    state: str
    trust_score: float
    forwarding_tendency: float
    influence: float
    risk_appetite: float
    connectivity: float
    leak_probability: float
    lat: float
    lon: float
    metadata: Dict[str, Any] = field(default_factory=dict)

    def transmission_risk(self, peer: "Agent", layer: str) -> float:
        """Estimate the probability of transmission over a connection."""
        base = self.forwarding_tendency * peer.trust_score
        channel_factor = 1.0 if layer in ["telegram", "whatsapp"] else 0.75
        geography_factor = 1.0 - min(0.7, self.distance_to(peer) / 1200)
        risk = base * channel_factor * geography_factor * self.influence
        return max(0.0, min(1.0, risk))

    def distance_to(self, peer: "Agent") -> float:
        """Haversine approximation used for geographic attenuation."""
        from math import radians, sin, cos, sqrt, atan2

        lat1, lon1 = radians(self.lat), radians(self.lon)
        lat2, lon2 = radians(peer.lat), radians(peer.lon)
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
        c = 2 * atan2(sqrt(a), sqrt(1 - a))
        return 6371.0 * c

    def should_forward(self) -> bool:
        return random.random() < self.forwarding_tendency


class Student(Agent):
    pass


class CoachingCenter(Agent):
    pass


class TelegramChannel(Agent):
    pass


class Broker(Agent):
    pass


class PoliceAdmin(Agent):
    def transmission_risk(self, peer: "Agent", layer: str) -> float:
        return 0.0
