from dataclasses import dataclass,asdict,replace
from itertools import product
from statistics import fmean
import random,json
from pathlib import Path
from .config import SimulationConfig
from .simulation import ECCRSimulation
from .margin import MarginWeights,score_margin
@dataclass(frozen=True)
class CalibrationConfig:
 train_runs_per_scenario:int=6; validation_runs_per_scenario:int=3; random_candidates:int=250; seed:int=20261015
 topologies:tuple=("grid","random","modular"); damage_modes:tuple=("random","targeted","correlated")
 def to_dict(self):return asdict(self)
def scenarios(base):
 for top,mode,dp,di,ap,ai,delay,cost,coup in product(("grid","random","modular"),("random","targeted","correlated"),(.025,.06,.12),(.12,.24,.38),(.03,.09,.18),(.08,.17,.28),(0,2,6),(0.,.025,.07),(0.,.35,.8)):
  # Deterministic thinning keeps domain coverage but bounds runtime.
  key=hash((top,mode,dp,di,ap,ai,delay,cost,coup)) & 0xffffffff
  if key%37==0:yield replace(base,topology=top,damage_mode=mode,damage_probability=dp,damage_intensity=di,adaptation_probability=ap,adaptation_intensity=ai,adaptation_delay=delay,adaptation_cost=cost,neighbor_damage_coupling=coup)
def dataset(base,cfg,runs,seed_offset):
 rows=[]
 for si,c in enumerate(scenarios(base)):
  for r in range(runs):
   result=ECCRSimulation(replace(c,seed=cfg.seed+seed_offset+si*1009+r)).run();rows.append({"features":result["features"],"resilient":result["resilient"]})
 return rows
def metrics(rows,w):
 tp=tn=fp=fn=0
 for row in rows:
  pred=score_margin(row["features"],w)["predicted_resilient"];actual=row["resilient"]
  tp+=pred and actual;tn+=(not pred) and (not actual);fp+=pred and not actual;fn+=(not pred) and actual
 tpr=tp/(tp+fn) if tp+fn else 0.;tnr=tn/(tn+fp) if tn+fp else 0.;bal=(tpr+tnr)/2
 return {"balanced_accuracy":bal,"accuracy":(tp+tn)/max(1,tp+tn+fp+fn),"sensitivity_resilient":tpr,"specificity_collapse":tnr,"tp":tp,"tn":tn,"fp":fp,"fn":fn,"n":tp+tn+fp+fn}
def candidate(rng):
 # Log-uniform-ish rate scale plus bounded interpretable coefficients.
 return MarginWeights(rate_balance=10**rng.uniform(-.3,1.2),health_reserve=rng.uniform(0,.18),resource_reserve=rng.uniform(0,.14),adaptation_delay=rng.uniform(0,.16),damage_anisotropy=rng.uniform(0,.18),adaptation_cost=rng.uniform(0,.12),intercept=rng.uniform(-.12,.06))
def calibrate_weights(base=None,cfg=None):
 base=base or SimulationConfig();cfg=cfg or CalibrationConfig();rng=random.Random(cfg.seed)
 train=dataset(base,cfg,cfg.train_runs_per_scenario,0);valid=dataset(base,cfg,cfg.validation_runs_per_scenario,10_000_000)
 defaults=MarginWeights();best=defaults;best_m=metrics(train,best)
 for _ in range(cfg.random_candidates):
  w=candidate(rng);m=metrics(train,w)
  # Prefer balanced accuracy, then fewer false negatives, then simpler L1 norm.
  key=(m["balanced_accuracy"],m["sensitivity_resilient"],-sum(abs(x) for x in w.to_dict().values()))
  old=(best_m["balanced_accuracy"],best_m["sensitivity_resilient"],-sum(abs(x) for x in best.to_dict().values()))
  if key>old:best,best_m=w,m
 return {"calibration_config":cfg.to_dict(),"base_config":base.to_dict(),"weights":best.to_dict(),"train":best_m,"validation":metrics(valid,best),"default_validation":metrics(valid,defaults),"train_size":len(train),"validation_size":len(valid),"method":"Monte Carlo estratificado por cenários + busca aleatória; seleção por balanced accuracy; validação com sementes separadas"}
def save_calibration(result,path):Path(path).write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding="utf-8")
