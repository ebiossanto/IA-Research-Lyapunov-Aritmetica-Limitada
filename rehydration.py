import json, hashlib, os
from pathlib import Path

# Coletar todos os artefatos e seus hashes
artefatos = []

# Pasta experiments/results/
results_dir = Path('experiments/results')
if results_dir.exists():
    for f in sorted(results_dir.glob('*.json')):
        with open(f, 'r', encoding='utf-8') as fh:
            data = json.load(fh)
        sha = hashlib.sha256(json.dumps(data, sort_keys=True).encode('utf-8')).hexdigest()
        size = f.stat().st_size
        artefatos.append({
            'arquivo': f.name,
            'sha256': sha,
            'bytes': size,
            'caminho': str(f)
        })

# Pasta ECCR results/
eccr_dir = Path('ECCR/eccr_simulator_minimo/results')
if eccr_dir.exists():
    for f in sorted(eccr_dir.glob('*.json')):
        with open(f, 'r', encoding='utf-8') as fh:
            data = json.load(fh)
        sha = hashlib.sha256(json.dumps(data, sort_keys=True).encode('utf-8')).hexdigest()
        size = f.stat().st_size
        artefatos.append({
            'arquivo': 'ECCR/' + f.name,
            'sha256': sha,
            'bytes': size,
            'caminho': str(f)
        })

# Índice de artefatos
idx_path = Path('experiments/results/indice_artefatos.json')
if idx_path.exists():
    with open(idx_path, 'r', encoding='utf-8') as fh:
        idx = json.load(fh)
    for a in idx.get('artefatos', []):
        # Verificar se já foi adicionado
        existe = any(a['arquivo'] == ar['arquivo'] for ar in artefatos)
        if not existe:
            # Adicionar do índice diretamente (já tem sha256 e bytes)
            artefatos.append({
                'arquivo': a['arquivo'],
                'sha256': a['sha256'],
                'bytes': a['bytes'],
                'caminho': os.path.join('experiments/results', a['arquivo'])
            })

# Ordenar por nome de arquivo
artefatos.sort(key=lambda x: x['arquivo'])

# Gerar conteúdo do REHYDRATION.md
linhas = []
linhas.append("# REHYDRATION.md - Comandos de Reprodução do Workspace IA-RESEARCH")
linhas.append("=" * 60)
linhas.append("")
linhas.append("Semente fixa: SEED = 20261015 em todo o código")
linhas.append("")
linhas.append("## Índice de Artefatos (SHA-256)")
linhas.append("-" * 60)

for a in artefatos:
    linhas.append(f"- `{a['arquivo']}`: SHA-256 = `{a['sha256']}` ({a['bytes']} bytes)")

linhas.append("")
linhas.append("## Reprodução de Experimentos")

# Experimentos pytest
linhas.append("")
linhas.append("### E1-E5 Experimentos Numéricos")
linhas.append("```bash")
linhas.append("cd C:\\IC-Lyapunov")
linhas.append("python -m pytest experiments/tests/ -v --tb=short")
linhas.append("```")
linhas.append("Expected: 26/26 tests passing deterministically with seed 20261015")

# Experimento E5
linhas.append("")
linhas.append("### E5: Redução halting→bacia")
linhas.append("```bash")
linhas.append("cd C:\\IC-Lyapunov\\experiments")
linhas.append("python run_experimentos.py --experimento E5")
linhas.append("```")
linhas.append("Expected: 7/7 concordance on halting→basin reduction → undecidibility confirmed")

# Experimento E2 (Kolmogorov complexity)
linhas.append("")
linhas.append("### E2: Proxy Kolmogorov vs H1")
linhas.append("```bash")
linhas.append("cd C:\\IC-Lyapunov\\experiments")
linhas.append("python run_experimentos.py --experimento E2")
linhas.append("```")
linhas.append("Expected: proxy Kolmogorov refutes H1 for z²+c (frontier 0.140 vs random 3.77)")

# Simulações ECCR
linhas.append("")
linhas.append("### Simulações ECCR")
linhas.append("```bash")
linhas.append("cd C:\\IC-Lyapunov\\ECCR\\eccr_simulator_minimo")
linhas.append("python -m pytest tests/ -v")
linhas.append("```")
linhas.append("Expected: 5/5 tests passing with seed 20261015")

linhas.append("")
linhas.append("### Simulação Individual (R_star < 1)")
linhas.append("```bash")
linhas.append("cd C:\\IC-Lyapunov\\ECCR\\eccr_simulator_minimo")
linhas.append("python -m eccr.cli --mode single --topology modular --damage-mode random --nodes 50 --steps 50 --seed 20261015 --output results/single.json")
linhas.append("```")
linhas.append("Expected: R_star = 0.526 < 1, system not collapsed")

linhas.append("")
linhas.append("### Monte Carlo ECCR (30 runs)")
linhas.append("```bash")
linhas.append("cd C:\\IC-Lyapunov\\ECCR\\eccr_simulator_minimo")
linhas.append("python -m eccr.cli --mode monte-carlo --topology modular --damage-mode random --nodes 50 --steps 50 --runs 30 --seed 20261015 --output results/monte_carlo.json")
linhas.append("```")
linhas.append("Expected: collapse_probability = 0.0, mean_R_star = 0.573")

linhas.append("")
linhas.append("### Topologias Variadas (nós 100 e 200)")
linhas.append("```bash")
linhas.append("cd C:\\IC-Lyapunov\\ECCR\\eccr_simulator_minimo")
linhas.append("python test_topologies.py")
linhas.append("```")
linhas.append("Expected: R_star < 1 for all: modular(0.962), grid(0.725), random(0.988)")

# Formalização Lean
linhas.append("")
linhas.append("### Formalização Lean 4")
linhas.append("```bash")
linhas.append("cd C:\\IC-Lyapunov\\formal")
linhas.append("lake build LyapunovCert.Basic")
linhas.append("lake build LyapunovCert.Lemas")
linhas.append("lake build LyapunovCert.Verificador")
linhas.append("lake build LyapunovCert.S2")
linhas.append("```")
linhas.append("Expected: All modules compile successfully (7 jobs, 0 errors for Basic/Lemas/Verificador)")

linhas.append("")
linhas.append("### Verificar Certificação Ten-Proofs")
linhas.append("```bash")
linhas.append("cd C:\\IC-Lyapunov")
linhas.append("cat RELATORIO_INTEGRACAO_TEN_PROOFS.md")
linhas.append("```")
linhas.append("Expected: Certificate hash 81df03856b61c4fc34c89199b6c663de112b74221676465b3f6b868cc55b02eb (chain 20/20 verified)")

linhas.append("")
linhas.append("## Integridade de Dados")
linhas.append("Todos os experimentos utilizam semente fixa SEED = 20261015.")
linhas.append("Resultados congelados em arquivos JSON com hashes SHA-256 registrados no indice_artefatos.json.")
linhas.append("A cadeia de certificação Ten-Proofs possui níveis 0-4 completos com fundamento axiomático S12 em módulo LyapunovCert/S2.lean.")

# Escrever o arquivo
output_path = Path('REHYDRATION.md')
with open(output_path, 'w', encoding='utf-8') as f:
    f.write('\n'.join(linhas))

print(f"REHYDRATION.md criado com {len(artefatos)} artefatos indexados")
print(f"Arquivo salvo em: {output_path}")
print(f"\nTotal de artefatos indexados: {len(artefatos)}")
for a in artefatos:
    print(f"  - {a['arquivo']}: {a['sha256']} ({a['bytes']} bytes)")