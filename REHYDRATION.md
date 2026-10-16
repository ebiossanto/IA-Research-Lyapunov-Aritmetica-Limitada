# REHYDRATION.md - Comandos de Reprodução do Workspace IA-RESEARCH
============================================================

Semente fixa: SEED = 20261015 em todo o código

## Índice de Artefatos (SHA-256)
------------------------------------------------------------
- `ECCR/com_fatores1.json`: SHA-256 = `6e169e47e2e3d617e15acc3ba01cce2242dfc1ee0c280156b4eb3c4fa33d2f2a` (106568 bytes)
- `ECCR/com_fatores2.json`: SHA-256 = `35071ef962c83c61ffdb87fe1aebcf0db01bc172bbd878c3326e78e23a8589a4` (95331 bytes)
- `ECCR/com_fatores3.json`: SHA-256 = `b70663b58dfbc1834bad25f87514bb1bbe62a2d0a5bfa7252f0b50fa0b2a8ad8` (154293 bytes)
- `ECCR/counterexamples.json`: SHA-256 = `9a26fcf2ba406d4f3e87e05c6ad35cb01c9778d954a637f9bf4d0f80e506a19b` (6749 bytes)
- `ECCR/debug_config1.json`: SHA-256 = `6e169e47e2e3d617e15acc3ba01cce2242dfc1ee0c280156b4eb3c4fa33d2f2a` (106568 bytes)
- `ECCR/grid100.json`: SHA-256 = `b0ab2e1ec4271815e48a9803c6606311e259883091801b90a151dd9b1271b009` (159491 bytes)
- `ECCR/modular200.json`: SHA-256 = `16f8b961d289f4c58ebaafa2d1afb0e40e55e6ff361fbb784197ef42f0ab1f5f` (548232 bytes)
- `ECCR/monte_carlo.json`: SHA-256 = `95b87e12e59c1a9c8efadcc1fbd0130489c90afc54ac57f63347f8f5b3b57976` (19780 bytes)
- `ECCR/random100.json`: SHA-256 = `a06223ac0f31d4132260e8b6d97ecefdb2cc4d4375e60ff1c077e59637e77f03` (210047 bytes)
- `ECCR/sample_monte_carlo.json`: SHA-256 = `e1cf361e5d55290cf66bd68b4ad6c8f61bac3bb4e71c0166a09fc16bd4e37743` (3428 bytes)
- `ECCR/sample_single.json`: SHA-256 = `f79679aebdf975a491a1efd21c45d27527824e88d63454a576c5fde187fc11cd` (26765 bytes)
- `ECCR/single.json`: SHA-256 = `dcdf77dab175c4b80333b4e6bfaf112fa1bb216b32e06fbc5c31ab14719c80c7` (56382 bytes)
- `ECCR/topology_grid100_adapt.json`: SHA-256 = `3d255d532b6c17a829efe40e05956ec69bf97398e1e23761022270167b7ae9ed` (147494 bytes)
- `ECCR/topology_modular100_lowdamage.json`: SHA-256 = `05e10cfd519d1293bf0b766badbdfaaebdc2add198347bf8c66f734d05d47e9b` (82012 bytes)
- `ECCR/topology_random200_adapt.json`: SHA-256 = `7327406dac383a1a6675c360f39316ad3351fc5ac19da98eac17fd83caf4827c` (173526 bytes)
- `counterexamples.json`: SHA-256 = `9a26fcf2ba406d4f3e87e05c6ad35cb01c9778d954a637f9bf4d0f80e506a19b` (6749 bytes)
- `e1_inventario.json`: SHA-256 = `227ce368187bd55d289db4d25d719fda02f0a08711c2f86b599f207477256c3d` (3866 bytes)
- `e2_comparacao_graus.json`: SHA-256 = `cd7ca034152a89dc804c18271bf17ad0b74b087d00572a7e66b759f737bdb016` (7341 bytes)
- `e2_sintese.json`: SHA-256 = `0aa7e0c7a3b55cf82a6f4d4d52b6d73337ba9864b05c7099743406bbb1a74484` (3254 bytes)
- `e3_escalonamento.json`: SHA-256 = `3a42590e03869ae06d87bea1e9ddf051fadbfa51fe4aeb6983267a8f1b1082b4` (1083 bytes)
- `e4_verificar_vs_buscar.json`: SHA-256 = `af30fba7a7726407f4568e97ced388dc82e850a6cd35c78bc6dbee23c04d1425` (1284 bytes)
- `e5_ponte_H1.json`: SHA-256 = `9e14d2b561336b8181ed18ef0489da93df09fc3ebb725649dfdb81dc116f7b3e` (6487 bytes)
- `e_compilador_lyapunov_drat.json`: SHA-256 = `72bd3b319ed296422ed3f5ed7f720560e64446a85c2282ec8a99e8228647545d` (60932 bytes)
- `indice_artefatos.json`: SHA-256 = `a8174218f31e4cc15840d91384b4ca6c695bd87b7c6443ad613061fc729b48dd` (838 bytes)
- `monte_carlo.json`: SHA-256 = `95b87e12e59c1a9c8efadcc1fbd0130489c90afc54ac57f63347f8f5b3b57976` (19780 bytes)
- `single.json`: SHA-256 = `dcdf77dab175c4b80333b4e6bfaf112fa1bb216b32e06fbc5c31ab14719c80c7` (56382 bytes)

## Reprodução de Experimentos

### E1-E5 Experimentos Numéricos
```bash
cd C:\IC-Lyapunov
python -m pytest experiments/tests/ -v --tb=short
```
Expected: 26/26 tests passing deterministically with seed 20261015

### E5: Redução halting→bacia
```bash
cd C:\IC-Lyapunov\experiments
python run_experimentos.py --experimento E5
```
Expected: 7/7 concordance on halting→basin reduction → undecidibility confirmed

### E2: Proxy Kolmogorov vs H1
```bash
cd C:\IC-Lyapunov\experiments
python run_experimentos.py --experimento E2
```
Expected: proxy Kolmogorov refutes H1 for z²+c (frontier 0.140 vs random 3.77)

### Simulações ECCR
```bash
cd C:\IC-Lyapunov\ECCR\eccr_simulator_minimo
python -m pytest tests/ -v
```
Expected: 5/5 tests passing with seed 20261015

### Simulação Individual (R_star < 1)
```bash
cd C:\IC-Lyapunov\ECCR\eccr_simulator_minimo
python -m eccr.cli --mode single --topology modular --damage-mode random --nodes 50 --steps 50 --seed 20261015 --output results/single.json
```
Expected: R_star = 0.526 < 1, system not collapsed

### Monte Carlo ECCR (30 runs)
```bash
cd C:\IC-Lyapunov\ECCR\eccr_simulator_minimo
python -m eccr.cli --mode monte-carlo --topology modular --damage-mode random --nodes 50 --steps 50 --runs 30 --seed 20261015 --output results/monte_carlo.json
```
Expected: collapse_probability = 0.0, mean_R_star = 0.573

### Topologias Variadas (nós 100 e 200)
```bash
cd C:\IC-Lyapunov\ECCR\eccr_simulator_minimo
python test_topologies.py
```
Expected: R_star < 1 for all: modular(0.962), grid(0.725), random(0.988)

### Formalização Lean 4
```bash
cd C:\IC-Lyapunov\formal
lake build LyapunovCert.Basic
lake build LyapunovCert.Lemas
lake build LyapunovCert.Verificador
lake build LyapunovCert.S2
```
Expected: All modules compile successfully (7 jobs, 0 errors for Basic/Lemas/Verificador)

### Verificar Certificação Ten-Proofs
```bash
cd C:\IC-Lyapunov
cat RELATORIO_INTEGRACAO_TEN_PROOFS.md
```
Expected: Certificate hash 81df03856b61c4fc34c89199b6c663de112b74221676465b3f6b868cc55b02eb (chain 20/20 verified)

## Integridade de Dados
Todos os experimentos utilizam semente fixa SEED = 20261015.
Resultados congelados em arquivos JSON com hashes SHA-256 registrados no indice_artefatos.json.
A cadeia de certificação Ten-Proofs possui níveis 0-4 completos com fundamento axiomático S12 em módulo LyapunovCert/S2.lean.