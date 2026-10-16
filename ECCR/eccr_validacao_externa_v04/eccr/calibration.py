from dataclasses import dataclass,asdict,replace
from itertools import product
import random,json,hashlib
from pathlib import Path
from .config import SimulationConfig
from .simulation import ECCRSimulation
from .margin import MarginWeights,score_margin

@dataclass(frozen=True)
class CalibrationConfig:
 train_runs_per_scenario:int=6
 validation_runs_per_scenario:int=3
 random_candidates:int=250
 seed:int=20261015
 topologies:tuple=("grid","random","modular")
 damage_modes:tuple=("random","targeted","correlated")
 thinning_modulus:int=37
 def to_dict(self):return asdict(self)

def _stable_key(values):
 raw='|'.join(map(str,values)).encode('utf-8')
 return int.from_bytes(hashlib.sha256(raw).digest()[:8],'big')

def scenarios(base,cfg):
 space=product(cfg.topologies,cfg.damage_modes,(.025,.06,.12),(.12,.24,.38),(.03,.09,.18),(.08,.17,.28),(0,2,6),(0.,.025,.07),(0.,.35,.8))
 for vals in space:
  top,mode,dp,di,ap,ai,delay,cost,coup=vals
  if _stable_key(vals)%cfg.thinning_modulus==0:
   yield replace(base,topology=top,damage_mode=mode,damage_probability=dp,damage_intensity=di,adaptation_probability=ap,adaptation_intensity=ai,adaptation_delay=delay,adaptation_cost=cost,neighbor_damage_coupling=coup)

def dataset(base,cfg,runs,seed_offset):
 rows=[]
 for si,c in enumerate(scenarios(base,cfg)):
  for r in range(runs):
   result=ECCRSimulation(replace(c,seed=cfg.seed+seed_offset+si*1009+r)).run()
   rows.append({"features":result["features"],"resilient":result["resilient"],"topology":c.topology})
 return rows

def metrics(rows,w):
 tp=tn=fp=fn=0
 for row in rows:
  pred=score_margin(row["features"],w)["predicted_resilient"];actual=row["resilient"]
  tp+=bool(pred and actual);tn+=bool((not pred) and (not actual));fp+=bool(pred and not actual);fn+=bool((not pred) and actual)
 tpr=tp/(tp+fn) if tp+fn else 0.;tnr=tn/(tn+fp) if tn+fp else 0.
 return {"balanced_accuracy":(tpr+tnr)/2,"accuracy":(tp+tn)/max(1,tp+tn+fp+fn),"sensitivity_resilient":tpr,"specificity_collapse":tnr,"tp":tp,"tn":tn,"fp":fp,"fn":fn,"n":tp+tn+fp+fn}

def candidate(rng):
 return MarginWeights(rate_balance=10**rng.uniform(-.3,1.2),health_reserve=rng.uniform(0,.18),resource_reserve=rng.uniform(0,.14),adaptation_delay=rng.uniform(0,.16),damage_anisotropy=rng.uniform(0,.18),adaptation_cost=rng.uniform(0,.12),intercept=rng.uniform(-.12,.06))

def fit_weights(train,candidates,seed):
 rng=random.Random(seed);defaults=MarginWeights();best=defaults;best_m=metrics(train,best)
 for _ in range(candidates):
  w=candidate(rng);m=metrics(train,w)
  key=(m["balanced_accuracy"],m["sensitivity_resilient"],-sum(abs(x) for x in w.to_dict().values()))
  old=(best_m["balanced_accuracy"],best_m["sensitivity_resilient"],-sum(abs(x) for x in best.to_dict().values()))
  if key>old:best,best_m=w,m
 return best,best_m

def calibrate_weights(base=None,cfg=None):
 base=base or SimulationConfig();cfg=cfg or CalibrationConfig()
 train=dataset(base,cfg,cfg.train_runs_per_scenario,0);valid=dataset(base,cfg,cfg.validation_runs_per_scenario,10_000_000)
 best,best_m=fit_weights(train,cfg.random_candidates,cfg.seed);defaults=MarginWeights()
 return {"calibration_config":cfg.to_dict(),"weights":best.to_dict(),"train":best_m,"validation":metrics(valid,best),"default_validation":metrics(valid,defaults),"train_size":len(train),"validation_size":len(valid)}

def external_family_validation(holdout="grid",base=None,cfg=None):
 base=base or SimulationConfig();cfg=cfg or CalibrationConfig()
 all_top=("grid","random","modular")
 if holdout not in all_top:raise ValueError("holdout deve ser grid, random ou modular")
 train_top=tuple(x for x in all_top if x!=holdout)
 train_cfg=replace(cfg,topologies=train_top)
 test_cfg=replace(cfg,topologies=(holdout,))
 train=dataset(base,train_cfg,cfg.train_runs_per_scenario,0)
 external=dataset(base,test_cfg,cfg.validation_runs_per_scenario,20_000_000)
 best,train_m=fit_weights(train,cfg.random_candidates,cfg.seed)
 default=MarginWeights()
 return {"protocol":"leave-one-topology-family-out","held_out_topology":holdout,"training_topologies":list(train_top),"strict_separation":True,"weights":best.to_dict(),"train":train_m,"external_validation":metrics(external,best),"default_external_validation":metrics(external,default),"train_size":len(train),"external_size":len(external),"seed_train_base":cfg.seed,"seed_external_base":cfg.seed+20_000_000,"warning":"Validação externa relativa ao gerador ECCR; não equivale a validação em dados reais."}

def save_calibration(result,path):
 p=Path(path);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
