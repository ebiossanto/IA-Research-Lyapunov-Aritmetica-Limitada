import argparse,json
from pathlib import Path
from .config import SimulationConfig
from .simulation import ECCRSimulation
from .margin import MarginWeights
from .calibration import CalibrationConfig,calibrate_weights,save_calibration
def main():
 p=argparse.ArgumentParser();p.add_argument("--mode",choices=["single","calibrate"],default="single");p.add_argument("--candidates",type=int,default=250);p.add_argument("--train-runs",type=int,default=6);p.add_argument("--validation-runs",type=int,default=3);p.add_argument("--output",default="results/result.json");a=p.parse_args()
 if a.mode=="calibrate":data=calibrate_weights(cfg=CalibrationConfig(train_runs_per_scenario=a.train_runs,validation_runs_per_scenario=a.validation_runs,random_candidates=a.candidates));save_calibration(data,a.output)
 else:data=ECCRSimulation(SimulationConfig()).run();Path(a.output).parent.mkdir(parents=True,exist_ok=True);Path(a.output).write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding="utf-8")
 print(json.dumps(data,indent=2,ensure_ascii=False))
if __name__=="__main__":main()
