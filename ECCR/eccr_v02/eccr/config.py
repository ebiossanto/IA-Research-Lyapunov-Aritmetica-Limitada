from dataclasses import dataclass, asdict
@dataclass(frozen=True)
class SimulationConfig:
 nodes:int=100; topology:str="modular"; edge_probability:float=.06; modules:int=4; inter_module_probability:float=.008
 initial_health:float=1.; functional_threshold:float=.45; damage_probability:float=.05; damage_intensity:float=.20; damage_mode:str="random"
 adaptation_probability:float=.08; adaptation_intensity:float=.15; adaptation_delay:int=1; adaptation_cost:float=.015
 neighbor_damage_coupling:float=.18; neighbor_adaptation_coupling:float=.12; resource_budget:float=25.; steps:int=200
 collapse_fraction:float=.35; recovery_window:int=15; seed:int=42
 def validate(self):
  if self.nodes<4 or self.steps<1: raise ValueError("nodes>=4 e steps>=1")
  if self.topology not in {"grid","random","modular"}: raise ValueError("topologia inválida")
  if self.damage_mode not in {"random","targeted","correlated"}: raise ValueError("modo de dano inválido")
  for n in ("edge_probability","inter_module_probability","damage_probability","adaptation_probability","collapse_fraction"):
   if not 0<=getattr(self,n)<=1: raise ValueError(f"{n} fora de [0,1]")
 def to_dict(self): return asdict(self)
