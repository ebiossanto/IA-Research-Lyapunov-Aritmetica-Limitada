# Simulador ECCR 0.2 - margem corrigida

Implementa dano, adaptação, recursos, atraso, anisotropia e a margem:

`M_ECCR = alpha(lambda_a-lambda_d) + beta H + gamma B - delta tau - epsilon A - zeta C`

- `H`: reserva de saúde em relação ao limiar funcional.
- `B`: reserva normalizada de recursos.
- `tau`: atraso normalizado pelo horizonte.
- `A`: anisotropia do dano, combinando Gini e baixa entropia.
- `C`: custo adaptativo normalizado pela intensidade de adaptação.

Os pesos padrão são hipóteses iniciais, não coeficientes validados. A saída registra pesos, características e componentes para auditoria.

## Executar

```bash
python -m unittest discover -s tests -v
python -m eccr.cli --mode single --output results/single.json
python -m eccr.cli --mode monte-carlo --runs 30 --output results/mc.json
python -m eccr.cli --mode counterexamples --runs 10 --output results/counterexamples.json
```

## Pesos personalizados

```python
from eccr import SimulationConfig, ECCRSimulation, CorrectedMarginWeights
w = CorrectedMarginWeights(health_reserve=.10, damage_anisotropy=.08)
r = ECCRSimulation(SimulationConfig(), margin_weights=w).run()
print(r.summary["M_ECCR"], r.summary["components"])
```
