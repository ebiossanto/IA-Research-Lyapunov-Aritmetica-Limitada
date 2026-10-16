from dataclasses import dataclass,asdict
@dataclass(frozen=True)
class SimulationConfig:
 nodes:int=80; topology:str="modular"; edge_probability:float=.07; modules:int=4; inter_module_probability:float=.01
 initial_health:float=1.; functional_threshold:float=.45; damage_probability:float=.05; damage_intensity:float=.20; damage_mode:str="random"
 adaptation_probability:float=.08; adaptation_intensity:float=.15; adaptation_delay:int=1; adaptation_cost:float=.015
 neighbor_damage_coupling:float=.18; neighbor_adaptation_coupling:float=.12; resource_budget:float=20.; steps:int=120
 collapse_fraction:float=.35; seed:int=42
 def validate(self):
  if self.nodes<4 or self.steps<1: raise ValueError("nodes>=4 e steps>=1")
  if self.topology not in {"grid","random","modular"}: raise ValueError("topologia inválida")
  if self.damage_mode not in {"random","targeted","correlated"}: raise ValueError("dano inválido")
 def to_dict(self):return asdict(self)
