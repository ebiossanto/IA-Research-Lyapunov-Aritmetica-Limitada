from dataclasses import dataclass,asdict
import math
EPS=1e-12
@dataclass(frozen=True)
class MarginWeights:
 rate_balance:float=1.; health_reserve:float=.08; resource_reserve:float=.04; adaptation_delay:float=.04; damage_anisotropy:float=.05; adaptation_cost:float=.03; intercept:float=0.
 def to_dict(self):return asdict(self)
def gini(xs):
 v=sorted(max(0.,x) for x in xs);n=len(v);s=sum(v)
 return 0. if not n or s<=EPS else 2*sum((i+1)*x for i,x in enumerate(v))/(n*s)-(n+1)/n
def entropy(xs):
 v=[max(0.,x) for x in xs];s=sum(v);n=len(v)
 if n<=1 or s<=EPS:return 0.
 return -sum((x/s)*math.log(x/s) for x in v if x>EPS)/math.log(n)
def anisotropy(deficits):
 return 0. if sum(deficits)<=EPS else min(1.,max(0.,.5*gini(deficits)+.5*(1-entropy(deficits))))
def margin_features(*,lambda_damage,lambda_adapt,mean_health,functional_threshold,resource_remaining,resource_budget,adaptation_delay,steps,damage_anisotropy,adaptation_cost,adaptation_intensity):
 return {"rate_balance":lambda_adapt-lambda_damage,"health_reserve":max(-1.,min(1.,(mean_health-functional_threshold)/max(EPS,1-functional_threshold))),"resource_reserve":max(0.,min(1.,resource_remaining/max(EPS,resource_budget))),"adaptation_delay":max(0.,min(1.,adaptation_delay/max(1,steps))),"damage_anisotropy":max(0.,min(1.,damage_anisotropy)),"adaptation_cost":max(0.,min(1.,adaptation_cost/max(EPS,adaptation_intensity)))}
def score_margin(f,w):
 terms={"intercept":w.intercept,"rate_balance":w.rate_balance*f["rate_balance"],"health_reserve":w.health_reserve*f["health_reserve"],"resource_reserve":w.resource_reserve*f["resource_reserve"],"adaptation_delay_penalty":-w.adaptation_delay*f["adaptation_delay"],"damage_anisotropy_penalty":-w.damage_anisotropy*f["damage_anisotropy"],"adaptation_cost_penalty":-w.adaptation_cost*f["adaptation_cost"]}
 m=sum(terms.values());return {"M_ECCR":m,"predicted_resilient":m>0,"components":terms}
