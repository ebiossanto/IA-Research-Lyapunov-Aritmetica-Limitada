from statistics import fmean
from collections import deque
import random
from .topology import build
from .margin import MarginWeights,margin_features,score_margin,anisotropy,EPS
class ECCRSimulation:
 def __init__(self,c,weights=None):
  c.validate();self.c=c;self.w=weights or MarginWeights();self.r=random.Random(c.seed);self.g=build(c.topology,c.nodes,c.edge_probability,c.modules,c.inter_module_probability,self.r);self.h=[c.initial_health]*c.nodes;self.resource=c.resource_budget;self.pending=deque()
 def targets(self):
  c=self.c
  if c.damage_mode=="random":return [i for i in range(c.nodes) if self.r.random()<c.damage_probability]
  k=max(1,round(c.nodes*c.damage_probability))
  if c.damage_mode=="targeted":return sorted(range(c.nodes),key=lambda i:len(self.g[i]),reverse=True)[:k]
  s=self.r.randrange(c.nodes);pool=[s]+sorted(self.g[s]);return (pool+[i for i in range(c.nodes) if i not in pool])[:k]
 def run(self):
  c=self.c;series=[]
  for step in range(c.steps):
   snap=self.h[:];before=sum(self.h)
   for i in self.targets():
    nd=fmean(1-snap[j] for j in self.g[i]) if self.g[i] else 0.;self.h[i]=max(0.,self.h[i]-c.damage_intensity*(1+c.neighbor_damage_coupling*nd))
   damage=(before-sum(self.h))/c.nodes
   for i,h in enumerate(self.h):
    support=fmean(self.h[j] for j in self.g[i]) if self.g[i] else 0.
    if h<1 and self.resource>0 and self.r.random()<min(1.,c.adaptation_probability*(1+c.neighbor_adaptation_coupling*support)):self.pending.append((step+c.adaptation_delay,i,c.adaptation_intensity))
   before=sum(self.h);carry=deque()
   while self.pending:
    due,i,x=self.pending.popleft()
    if due>step:carry.append((due,i,x));continue
    affordable=max(0.,self.resource-c.adaptation_cost)
    if affordable<=0:continue
    old=self.h[i];self.h[i]=min(1.,old+min(x,affordable));actual=self.h[i]-old
    if actual>0:self.resource-=actual+c.adaptation_cost
   self.pending=carry;adapt=(sum(self.h)-before)/c.nodes;functional=sum(x>=c.functional_threshold for x in self.h)/c.nodes
   series.append({"damage":damage,"adaptation":adapt,"functional":functional})
  ld=fmean(x["damage"] for x in series);la=fmean(x["adaptation"] for x in series);collapsed=any(1-x["functional"]>=c.collapse_fraction for x in series)
  f=margin_features(lambda_damage=ld,lambda_adapt=la,mean_health=fmean(self.h),functional_threshold=c.functional_threshold,resource_remaining=self.resource,resource_budget=c.resource_budget,adaptation_delay=c.adaptation_delay,steps=c.steps,damage_anisotropy=anisotropy([1-x for x in self.h]),adaptation_cost=c.adaptation_cost,adaptation_intensity=c.adaptation_intensity)
  s=score_margin(f,self.w)
  return {"features":f,"M_ECCR":s["M_ECCR"],"predicted_resilient":s["predicted_resilient"],"components":s["components"],"collapsed":collapsed,"resilient":not collapsed,"final_health":fmean(self.h),"final_functional":series[-1]["functional"]}
