import unittest
from eccr import *
from eccr.monte_carlo import run_monte_carlo
class T(unittest.TestCase):
 def test_determinism(self):
  c=SimulationConfig(nodes=20,steps=10);self.assertEqual(ECCRSimulation(c).run().summary,ECCRSimulation(c).run().summary)
 def test_margin_sum(self):
  s=ECCRSimulation(SimulationConfig(nodes=20,steps=10)).run().summary;self.assertAlmostEqual(s["M_ECCR"],sum(s["components"].values()))
 def test_reserves_rewarded(self):
  k=dict(lambda_damage=.02,lambda_adapt=.01,functional_threshold=.45,resource_budget=10,adaptation_delay=2,steps=100,damage_anisotropy_value=.3,adaptation_cost=.02,adaptation_intensity=.1)
  self.assertGreater(corrected_margin(mean_health=.9,resource_remaining=9,**k)["M_ECCR"],corrected_margin(mean_health=.5,resource_remaining=1,**k)["M_ECCR"])
 def test_penalties(self):
  k=dict(lambda_damage=.01,lambda_adapt=.01,mean_health=.8,functional_threshold=.45,resource_remaining=5,resource_budget=10,steps=100,adaptation_cost=.01,adaptation_intensity=.1)
  self.assertGreater(corrected_margin(adaptation_delay=0,damage_anisotropy_value=0,**k)["M_ECCR"],corrected_margin(adaptation_delay=100,damage_anisotropy_value=1,**k)["M_ECCR"])
 def test_mc(self):self.assertEqual(run_monte_carlo(SimulationConfig(nodes=20,steps=5),3)["runs"],3)
if __name__=="__main__":unittest.main()
