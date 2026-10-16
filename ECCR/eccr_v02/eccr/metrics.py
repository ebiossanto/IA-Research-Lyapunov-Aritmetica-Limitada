from dataclasses import dataclass,asdict
from statistics import fmean
import math
EPS=1e-12
@dataclass(frozen=True)
class CorrectedMarginWeights:
 rate_balance:float=1.; health_reserve:float=.08; resource_reserve:float=.04
 adaptation_delay:float=.04; damage_anisotropy:float=.05; adaptation_cost:float=.03
 def validate(self):
  if any(v<0 or not math.isfinite(v) for v in asdict(self).values()): raise ValueError("pesos inválidos")
 def to_dict(self):return asdict(self)
def gini(xs):
 v=sorted(max(0.,x) for x in xs); n=len(v); s=sum(v)
 return 0. if not n or s<=EPS else 2*sum((i+1)*x for i,x in enumerate(v))/(n*s)-(n+1)/n
def entropy(xs):
 v=[max(0.,x) for x in xs]; s=sum(v); n=len(v)
 if n<=1 or s<=EPS:return 0.
 return -sum((x/s)*math.log(x/s) for x in v if x>EPS)/math.log(n)
def damage_anisotropy(deficits):
 return 0. if sum(deficits)<=EPS else min(1.,max(0.,.5*gini(deficits)+.5*(1-entropy(deficits))))
def linear_rate(v):
 n=len(v)
 if n<2:return 0.
 mx=(n-1)/2; my=fmean(v); den=sum((i-mx)**2 for i in range(n))
 return sum((i-mx)*(y-my) for i,y in enumerate(v))/den if den else 0.
def recovery_time(v,baseline,window,tol=.05):
 target=baseline*(1-tol); start=next((i for i,x in enumerate(v) if x<target),None)
 if start is None:return None
 return next((i-start for i in range(start+1,len(v)) if len(v[i:i+window])==window and all(x>=target for x in v[i:i+window])),None)
def corrected_margin(*,lambda_damage,lambda_adapt,mean_health,functional_threshold,resource_remaining,resource_budget,adaptation_delay,steps,damage_anisotropy_value,adaptation_cost,adaptation_intensity,weights=None):
 w=weights or CorrectedMarginWeights(); w.validate()
 h=max(-1.,min(1.,(mean_health-functional_threshold)/max(EPS,1-functional_threshold)))
 b=max(0.,min(1.,resource_remaining/max(EPS,resource_budget)))
 t=max(0.,min(1.,adaptation_delay/max(1,steps)))
 a=max(0.,min(1.,damage_anisotropy_value)); c=max(0.,min(1.,adaptation_cost/max(EPS,adaptation_intensity)))
 terms={"rate_balance":w.rate_balance*(lambda_adapt-lambda_damage),"health_reserve":w.health_reserve*h,"resource_reserve":w.resource_reserve*b,"adaptation_delay_penalty":-w.adaptation_delay*t,"damage_anisotropy_penalty":-w.damage_anisotropy*a,"adaptation_cost_penalty":-w.adaptation_cost*c}
 m=sum(terms.values())
 return {"M_ECCR":m,"predicted_resilient":m>0,"components":terms,"features":{"health_reserve":h,"resource_reserve":b,"adaptation_delay":t,"damage_anisotropy":a,"adaptation_cost":c},"weights":w.to_dict()}
