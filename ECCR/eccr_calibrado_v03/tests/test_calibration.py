import unittest
from eccr import *
from eccr.calibration import metrics
class Tests(unittest.TestCase):
 def test_margin_direction(self):
  f={"rate_balance":.01,"health_reserve":.8,"resource_reserve":.8,"adaptation_delay":.1,"damage_anisotropy":.1,"adaptation_cost":.1};self.assertTrue(score_margin(f,MarginWeights())["M_ECCR"]>0)
 def test_metrics_perfect(self):
  rows=[{"features":{"rate_balance":1,"health_reserve":0,"resource_reserve":0,"adaptation_delay":0,"damage_anisotropy":0,"adaptation_cost":0},"resilient":True},{"features":{"rate_balance":-1,"health_reserve":0,"resource_reserve":0,"adaptation_delay":0,"damage_anisotropy":0,"adaptation_cost":0},"resilient":False}];self.assertEqual(metrics(rows,MarginWeights()),{"balanced_accuracy":1.,"accuracy":1.,"sensitivity_resilient":1.,"specificity_collapse":1.,"tp":1,"tn":1,"fp":0,"fn":0,"n":2})
 def test_determinism(self):
  c=SimulationConfig(nodes=20,steps=10);self.assertEqual(ECCRSimulation(c).run(),ECCRSimulation(c).run())
if __name__=="__main__":unittest.main()
