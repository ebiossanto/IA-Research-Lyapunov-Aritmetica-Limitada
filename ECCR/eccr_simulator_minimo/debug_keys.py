import json, hashlib
from pathlib import Path
from eccr.simulation import ECCRSimulation
from eccr.config import SimulationConfig

config1 = SimulationConfig(
    nodes=50,
    topology='modular',
    damage_mode='random',
    adaptation_delay=3,
    adaptation_cost=0.05,
    neighbor_damage_coupling=0.3,
    neighbor_adaptation_coupling=0.15,
    resource_budget=20.0,
    steps=100,
    seed=20261015
)

sim = ECCRSimulation(config1)
result = sim.run()
result_dict = result.to_dict()

# R_star está dentro de summary
summary = result_dict.get("summary", {})
R_star = summary.get("R_star", "N/A")
collapsed = result_dict.get("collapsed", "N/A")
final_mh = summary.get("final_mean_health", "N/A")
final_ff = summary.get("final_functional_fraction", "N/A")

print(f"R_star: {R_star}")
print(f"Collapsed: {collapsed}")
print(f"final_mean_health: {final_mh}")
print(f"final_functional_fraction: {final_ff}")

# Salvar para inspeção
output_path = Path('results\\debug_config1.json')
output_path.parent.mkdir(exist_ok=True, parents=True)
output_path.write_text(json.dumps(result_dict, indent=2, ensure_ascii=False), encoding='utf-8')

# Also print config
print("\nConfig usada:")
print(f"  nodes={config1.nodes}, topology={config1.topology}")
print(f"  adaptation_delay={config1.adaptation_delay}, adaptation_cost={config1.adaptation_cost}")
print(f"  neighbor_damage_coupling={config1.neighbor_damage_coupling}")
print(f"  neighbor_adaptation_coupling={config1.neighbor_adaptation_coupling}")
print(f"  resource_budget={config1.resource_budget}")

PYEOF