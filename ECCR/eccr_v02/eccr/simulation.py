from dataclasses import dataclass,asdict
from collections import deque
from statistics import fmean
from pathlib import Path
import random,json
from .config import SimulationConfig
from .topology import build
from .metrics import *
@dataclass
class SimulationResult:
 config:dict; summary:dict; timeseries:list; events:list
 def to_dict(self):return asdict(self)
 def save_json(self,path):Path(path).write_text(json.dumps(self.to_dict(),indent=2,ensure_ascii=False),encoding="utf-8")
class ECCRSimulation:
 def __init__(self,config,margin_weights=None):
  config.validate(); self.c=config; self.w=margin_weights or CorrectedMarginWeights(); self.w.validate(); self.r=random.Random(config.seed)
  self.g=build(config.topology,config.nodes,config.edge_probability,config.modules,config.inter_module_probability,self.r)
  self.h=[config.initial_health]*config.nodes; self.resource=config.resource_budget; self.pending=deque(); self.events=[]; self.series=[]
 def targets(self):
  c=self.c
  if c.damage_mode=="random":return [i for i in range(c.nodes) if self.r.random()<c.damage_probability]
  k=max(1,round(c.nodes*c.damage_probability))
  if c.damage_mode=="targeted":return sorted(range(c.nodes),key=lambda i:len(self.g[i]),reverse=True)[:k]
  s=self.r.randrange(c.nodes); pool=[s]+sorted(self.g[s]); return (pool+[i for i in range(c.nodes) if i not in pool])[:k]
 def run(self):
  c=self.c
  for step in range(c.steps):
   snap=self.h[:]; bd=sum(self.h)
   for i in self.targets():
    deficit=fmean(1-snap[j] for j in self.g[i]) if self.g[i] else 0
    old=self.h[i]; self.h[i]=max(0.,old-c.damage_intensity*(1+c.neighbor_damage_coupling*deficit)); self.events.append({"step":step,"kind":"damage","node":i,"magnitude":old-self.h[i]})
   damage=(bd-sum(self.h))/c.nodes
   for i,h in enumerate(self.h):
    support=fmean(self.h[j] for j in self.g[i]) if self.g[i] else 0
    if h<1 and self.resource>0 and self.r.random()<min(1,c.adaptation_probability*(1+c.neighbor_adaptation_coupling*support)):self.pending.append((step+c.adaptation_delay,i,c.adaptation_intensity))
   ba=sum(self.h); carry=deque()
   while self.pending:
    due,i,x=self.pending.popleft()
    if due>step:carry.append((due,i,x));continue
    affordable=max(0.,self.resource-c.adaptation_cost)
    if affordable<=0:continue
    old=self.h[i];self.h[i]=min(1.,old+min(x,affordable)); actual=self.h[i]-old
    if actual>0:self.resource-=actual+c.adaptation_cost;self.events.append({"step":step,"kind":"adaptation","node":i,"magnitude":actual})
   self.pending=carry; adapt=(sum(self.h)-ba)/c.nodes
   functional=sum(x>=c.functional_threshold for x in self.h)/c.nodes
   self.series.append({"step":step,"mean_health":fmean(self.h),"functional_fraction":functional,"failed_fraction":1-functional,"damage":damage,"adaptation":adapt,"resource":self.resource,"damage_anisotropy":damage_anisotropy([1-x for x in self.h])})
  d=[x["damage"] for x in self.series];a=[x["adaptation"] for x in self.series];ld=fmean(d);la=fmean(a); collapsed=any(x["failed_fraction"]>=c.collapse_fraction for x in self.series)
  margin=corrected_margin(lambda_damage=ld,lambda_adapt=la,mean_health=self.series[-1]["mean_health"],functional_threshold=c.functional_threshold,resource_remaining=self.resource,resource_budget=c.resource_budget,adaptation_delay=c.adaptation_delay,steps=c.steps,damage_anisotropy_value=self.series[-1]["damage_anisotropy"],adaptation_cost=c.adaptation_cost,adaptation_intensity=c.adaptation_intensity,weights=self.w)
  summary={"lambda_damage":ld,"lambda_adapt":la,"R_star":la/ld if ld>EPS else 0.,**margin,"collapsed":collapsed,"final_mean_health":self.series[-1]["mean_health"],"final_functional_fraction":self.series[-1]["functional_fraction"],"first_collapse_step":next((x["step"] for x in self.series if x["failed_fraction"]>=c.collapse_fraction),None),"recovery_time":recovery_time([x["functional_fraction"] for x in self.series],1.,c.recovery_window),"resource_remaining":self.resource,"margem_corrigida_supported":margin["predicted_resilient"]==(not collapsed)}
  return SimulationResult(c.to_dict(),summary,self.series,self.events)
