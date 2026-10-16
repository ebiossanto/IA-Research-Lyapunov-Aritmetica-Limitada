import json, hashlib
from pathlib import Path
from eccr.simulation import ECCRSimulation
from eccr.config import SimulationConfig

results = []

# Teste 1: modular 100 nodes with low damage (should be resilient)
config1 = SimulationConfig(
    nodes=100,
    topology='modular',
    damage_mode='random',
    damage_probability=0.01,
    damage_intensity=0.1,
    adaptation_probability=0.20,
    adaptation_intensity=0.30,
    adaptation_delay=2,
    adaptation_cost=0.01,
    neighbor_damage_coupling=0.1,
    neighbor_adaptation_coupling=0.08,
    resource_budget=30.0,
    steps=100,
    seed=20261015
)

sim = ECCRSimulation(config1)
result = sim.run()
result_dict = result.to_dict()
summary = result_dict.get("summary", {})

r1 = {
    'teste': 1,
    'R_star': summary.get('R_star', 'N/A'),
    'final_mean_health': summary.get('final_mean_health', 'N/A'),
    'final_functional_fraction': summary.get('final_functional_fraction', 'N/A'),
    'collapsed': result_dict.get('collapsed', 'N/A'),
    'topology': config1.topology,
    'nodes': config1.nodes,
    'damage_prob': config1.damage_probability,
    'adapt_prob': config1.adaptation_probability,
}
results.append(r1)

# Salvar
output_path1 = Path('results\\topology_modular100_lowdamage.json')
output_path1.parent.mkdir(exist_ok=True, parents=True)
output_path1.write_text(json.dumps(result_dict, indent=2, ensure_ascii=False), encoding='utf-8')
sha1 = hashlib.sha256(json.dumps(result_dict, sort_keys=True).encode()).hexdigest()
size1 = output_path1.stat().st_size

# Teste 2: grid 100 nodes with high adaptation
config2 = SimulationConfig(
    nodes=100,
    topology='grid',
    damage_mode='random',
    damage_probability=0.02,
    damage_intensity=0.15,
    adaptation_probability=0.30,
    adaptation_intensity=0.25,
    adaptation_delay=1,
    adaptation_cost=0.01,
    neighbor_damage_coupling=0.1,
    neighbor_adaptation_coupling=0.05,
    resource_budget=25.0,
    steps=100,
    seed=20261015
)

sim2 = ECCRSimulation(config2)
result2 = sim2.run()
result_dict2 = result2.to_dict()
summary2 = result_dict2.get("summary", {})

r2 = {
    'teste': 2,
    'R_star': summary2.get('R_star', 'N/A'),
    'final_mean_health': summary2.get('final_mean_health', 'N/A'),
    'final_functional_fraction': summary2.get('final_functional_fraction', 'N/A'),
    'collapsed': result_dict2.get('collapsed', 'N/A'),
    'topology': config2.topology,
    'nodes': config2.nodes,
}
results.append(r2)

output_path2 = Path('results\\topology_grid100_adapt.json')
output_path2.parent.mkdir(exist_ok=True, parents=True)
output_path2.write_text(json.dumps(result_dict2, indent=2, ensure_ascii=False), encoding='utf-8')
sha2 = hashlib.sha256(json.dumps(result_dict2, sort_keys=True).encode()).hexdigest()
size2 = output_path2.stat().st_size

# Teste 3: random 200 nodes with very high adaptation
config3 = SimulationConfig(
    nodes=200,
    topology='random',
    damage_mode='random',
    damage_probability=0.01,
    damage_intensity=0.1,
    adaptation_probability=0.40,
    adaptation_intensity=0.35,
    adaptation_delay=1,
    adaptation_cost=0.005,
    neighbor_damage_coupling=0.05,
    neighbor_adaptation_coupling=0.03,
    resource_budget=40.0,
    steps=150,
    seed=20261015
)

sim3 = ECCRSimulation(config3)
result3 = sim3.run()
result_dict3 = result3.to_dict()
summary3 = result_dict3.get("summary", {})

r3 = {
    'teste': 3,
    'R_star': summary3.get('R_star', 'N/A'),
    'final_mean_health': summary3.get('final_mean_health', 'N/A'),
    'final_functional_fraction': summary3.get('final_functional_fraction', 'N/A'),
    'collapsed': result_dict3.get('collapsed', 'N/A'),
    'topology': config3.topology,
    'nodes': config3.nodes,
}
results.append(r3)

output_path3 = Path('results\\topology_random200_adapt.json')
output_path3.parent.mkdir(exist_ok=True, parents=True)
output_path3.write_text(json.dumps(result_dict3, indent=2, ensure_ascii=False), encoding='utf-8')
sha3 = hashlib.sha256(json.dumps(result_dict3, sort_keys=True).encode()).hexdigest()
size3 = output_path3.stat().st_size

# Atualizar índice
with open('indice_artefatos.json', 'r') as f:
    idx = json.load(f)

idx['artefatos'].extend([
    {'arquivo': 'topology_modular100_lowdamage.json', 'bytes': size1, 'sha256': sha1},
    {'arquivo': 'topology_grid100_adapt.json', 'bytes': size2, 'sha256': sha2},
    {'arquivo': 'topology_random200_adapt.json', 'bytes': size3, 'sha256': sha3},
])

with open('indice_artefatos.json', 'w') as f:
    json.dump(idx, f, indent=2)

# Printar resumo
print("=" * 60)
print("RESUMO TESTES TOPOLOGIA NÓS GRANDES")
print("=" * 60)
for r in results:
    print(f"\nTeste {r['teste']}:")
    print(f"  R_star: {r['R_star']}")
    print(f"  final_mean_health: {r['final_mean_health']}")
    print(f"  final_functional_fraction: {r['final_functional_fraction']}")
    print(f"  collapsed: {r['collapsed']}")
    print(f"  topology={r['topology']}, nodes={r['nodes']}")

print(f"\nTotal de artefatos no índice: {len(idx['artefatos'])}")