import argparse,json
from pathlib import Path
from .config import SimulationConfig
from .simulation import ECCRSimulation
from .monte_carlo import run_monte_carlo,search_counterexamples
def main():
 p=argparse.ArgumentParser();p.add_argument("--mode",choices=["single","monte-carlo","counterexamples"],default="single");p.add_argument("--nodes",type=int,default=100);p.add_argument("--steps",type=int,default=200);p.add_argument("--runs",type=int,default=30);p.add_argument("--output",default="results/result.json");a=p.parse_args();c=SimulationConfig(nodes=a.nodes,steps=a.steps)
 data=ECCRSimulation(c).run().to_dict() if a.mode=="single" else run_monte_carlo(c,a.runs) if a.mode=="monte-carlo" else {"counterexamples":search_counterexamples(c,a.runs)}
 q=Path(a.output);q.parent.mkdir(parents=True,exist_ok=True);q.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding="utf-8");print(json.dumps(data.get("summary",data),indent=2,ensure_ascii=False))
if __name__=="__main__":main()
