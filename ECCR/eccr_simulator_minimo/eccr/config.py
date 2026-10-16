from __future__ import annotations
from dataclasses import dataclass, asdict
from typing import Literal

Topology = Literal["grid", "random", "modular"]
DamageMode = Literal["random", "targeted", "correlated"]

@dataclass(frozen=True)
class SimulationConfig:
    """Configuração imutável de uma execução ECCR."""
    nodes: int = 100
    topology: Topology = "modular"
    edge_probability: float = 0.06
    modules: int = 4
    inter_module_probability: float = 0.008
    initial_health: float = 1.0
    functional_threshold: float = 0.45
    damage_probability: float = 0.05
    damage_intensity: float = 0.20
    damage_mode: DamageMode = "random"
    adaptation_probability: float = 0.08
    adaptation_intensity: float = 0.15
    adaptation_delay: int = 1
    adaptation_cost: float = 0.015
    neighbor_damage_coupling: float = 0.18
    neighbor_adaptation_coupling: float = 0.12
    resource_budget: float = 25.0
    steps: int = 200
    collapse_fraction: float = 0.35
    recovery_window: int = 15
    seed: int = 42

    def validate(self) -> None:
        if self.nodes < 4:
            raise ValueError("nodes deve ser >= 4")
        if self.steps < 1:
            raise ValueError("steps deve ser >= 1")
        if self.modules < 1 or self.modules > self.nodes:
            raise ValueError("modules deve estar entre 1 e nodes")
        for name in ("edge_probability", "inter_module_probability",
                     "damage_probability", "adaptation_probability",
                     "collapse_fraction"):
            value = getattr(self, name)
            if not 0.0 <= value <= 1.0:
                raise ValueError(f"{name} deve estar em [0,1]")
        if self.adaptation_delay < 0:
            raise ValueError("adaptation_delay deve ser >= 0")
        if min(self.damage_intensity, self.adaptation_intensity,
               self.adaptation_cost, self.resource_budget) < 0:
            raise ValueError("intensidades, custo e orçamento devem ser não negativos")

    def to_dict(self) -> dict:
        return asdict(self)
