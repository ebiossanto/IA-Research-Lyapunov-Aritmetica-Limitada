from dataclasses import replace
from statistics import fmean
from .simulation import ECCRSimulation
def run_monte_carlo(c,runs=30):
 r=[ECCRSimulation(replace(c,seed=c.seed+i)).run().summary for i in range(runs)]
 return {"runs":runs,"collapse_probability":fmean(float(x["collapsed"]) for x in r),"mean_M_ECCR":fmean(x["M_ECCR"] for x in r),"corrected_margin_accuracy":fmean(float(x["margem_corrigida_supported"]) for x in r),"individual":r}
def search_counterexamples(c,runs=5):
 out=[]
 for delay in (0,2,5):
  for cost in (0,.02,.08):
   q=run_monte_carlo(replace(c,adaptation_delay=delay,adaptation_cost=cost),runs); bad=sum(not x["margem_corrigida_supported"] for x in q["individual"])
   if bad:out.append({"delay":delay,"cost":cost,"contradictions":bad,**{k:q[k] for k in ("collapse_probability","mean_M_ECCR")}})
 return out
