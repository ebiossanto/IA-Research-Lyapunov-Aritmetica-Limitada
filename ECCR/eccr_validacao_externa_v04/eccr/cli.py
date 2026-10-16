import argparse,json
from pathlib import Path
from .config import SimulationConfig
from .simulation import ECCRSimulation
from .calibration import CalibrationConfig,calibrate_weights,external_family_validation,save_calibration
def main():
 p=argparse.ArgumentParser();p.add_argument('--mode',choices=['single','calibrate','external-family'],default='single');p.add_argument('--holdout',choices=['grid','random','modular'],default='grid');p.add_argument('--candidates',type=int,default=250);p.add_argument('--train-runs',type=int,default=6);p.add_argument('--validation-runs',type=int,default=3);p.add_argument('--output',default='results/result.json');a=p.parse_args();cfg=CalibrationConfig(train_runs_per_scenario=a.train_runs,validation_runs_per_scenario=a.validation_runs,random_candidates=a.candidates)
 if a.mode=='calibrate':data=calibrate_weights(cfg=cfg)
 elif a.mode=='external-family':data=external_family_validation(a.holdout,cfg=cfg)
 else:data=ECCRSimulation(SimulationConfig()).run()
 save_calibration(data,a.output);print(json.dumps(data,indent=2,ensure_ascii=False))
if __name__=='__main__':main()
