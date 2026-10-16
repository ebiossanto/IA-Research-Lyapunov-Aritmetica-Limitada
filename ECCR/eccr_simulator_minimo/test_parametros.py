import json, hashlib
from pathlib import Path
from eccr.simulation import ECCRSimulation
from eccr.config import SimulationConfig

results = []

# Teste 1: Base com delays e custos moderados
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
summary = result_dict.get("summary", {})

r1 = {
    'teste': 1,
    'R_star': summary.get('R_star', 'N/A'),
    'final_mean_health': summary.get('final_mean_health', 'N/A'),
    'final_functional_fraction': summary.get('final_functional_fraction', 'N/A'),
    'collapsed': result_dict.get('collapsed', 'N/A'),
    'adaptation_delay': config1.adaptation_delay,
    'adaptation_cost': config1.adaptation_cost,
    'neighbor_damage_coupling': config1.neighbor_damage_coupling,
    'neighbor_adaptation_coupling': config1.neighbor_adaptation_coupling,
    'resource_budget': config1.resource_budget,
}
results.append(r1)

# Salvar resultado 1
output_path1 = Path('results\\com_fatores1.json')
output_path1.parent.mkdir(exist_ok=True, parents=True)
output_path1.write_text(json.dumps(result_dict, indent=2, ensure_ascii=False), encoding='utf-8')
sha1 = hashlib.sha256(json.dumps(result_dict, sort_keys=True).encode()).hexdigest()
size1 = output_path1.stat().st_size

# Teste 2: Delay maior, custo maior, coupling maior
config2 = SimulationConfig(
    nodes=50,
    topology='modular',
    damage_mode='random',
    adaptation_delay=5,
    adaptation_cost=0.10,
    neighbor_damage_coupling=0.5,
    neighbor_adaptation_coupling=0.20,
    resource_budget=15.0,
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
    'adaptation_delay': config2.adaptation_delay,
    'adaptation_cost': config2.adaptation_cost,
    'neighbor_damage_coupling': config2.neighbor_damage_coupling,
    'neighbor_adaptation_coupling': config2.neighbor_adaptation_coupling,
    'resource_budget': config2.resource_budget,
}
results.append(r2)

output_path2 = Path('results\\com_fatores2.json')
output_path2.parent.mkdir(exist_ok=True, parents=True)
output_path2.write_text(json.dumps(result_dict2, indent=2, ensure_ascii=False), encoding='utf-8')
sha2 = hashlib.sha256(json.dumps(result_dict2, sort_keys=True).encode()).hexdigest()
size2 = output_path2.stat().st_size

# Teste 3: Health reserve maior (initial_health), budget maior
config3 = SimulationConfig(
    nodes=50,
    topology='modular',
    damage_mode='random',
    adaptation_delay=1,
    adaptation_cost=0.01,
    neighbor_damage_coupling=0.1,
    neighbor_adaptation_coupling=0.08,
    resource_budget=30.0,
    steps=100,
    initial_health=0.9,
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
    'adaptation_delay': config3.adaptation_delay,
    'adaptation_cost': config3.adaptation_cost,
    'neighbor_damage_coupling': config3.neighbor_damage_coupling,
    'neighbor_adaptation_coupling': config3.neighbor_adaptation_coupling,
    'resource_budget': config3.resource_budget,
    'initial_health': config3.initial_health,
}
results.append(r3)

output_path3 = Path('results\\com_fatores3.json')
output_path3.parent.mkdir(exist_ok=True, parents=True)
output_path3.write_text(json.dumps(result_dict3, indent=2, ensure_ascii=False), encoding='utf-8')
sha3 = hashlib.sha256(json.dumps(result_dict3, sort_keys=True).encode()).hexdigest()
size3 = output_path3.stat().st_size

# Atualizar índice
with open('indice_artefatos.json', 'r') as f:
    idx = json.load(f)

idx['artefatos'].extend([
    {'arquivo': 'com_fatores1.json', 'bytes': size1, 'sha256': sha1},
    {'arquivo': 'com_fatores2.json', 'bytes': size2, 'sha256': sha2},
    {'arquivo': 'com_fatores3.json', 'bytes': size3, 'sha256': sha3},
])

with open('indice_artefatos.json', 'w') as f:
    json.dump(idx, f, indent=2)

# Printar resumo
print("=" * 60)
print("RESUMO DOS TESTES COM FATORES ADICIONAIS")
print("=" * 60)
for r in results:
    print(f"\nTeste {r['teste']}:")
    print(f"  R_star: {r['R_star']}")
    print(f"  final_mean_health: {r['final_mean_health']}")
    print(f"  final_functional_fraction: {r['final_functional_fraction']}")
    print(f"  collapsed: {r['collapsed']}")
    print(f"  Parâmetros: delay={r['adaptation_delay']}, cost={r['adaptation_cost']}, "
          f"damage_coup={r['neighbor_damage_coupling']}, adapt_coup={r['neighbor_adaptation_coupling']}, "
          f"budget={r['resource_budget']}, initial_health={r.get('initial_health', 'N/A')}")

print(f"\nTotal de artefatos no índice: {len(idx['artefatos'])}")