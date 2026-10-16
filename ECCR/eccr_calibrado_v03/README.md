# ECCR 0.3: calibração Monte Carlo da margem corrigida

A calibração gera cenários multivariados com topologias, tipos de dano, intensidades, adaptação, atraso, custo e acoplamento diferentes. Usa sementes independentes para treino e validação.

## Executar a calibração incluída

```bash
python -m eccr.cli --mode calibrate --candidates 250 --train-runs 6 --validation-runs 3 --output results/calibration.json
```

## Calibração mais forte

```bash
python -m eccr.cli --mode calibrate --candidates 3000 --train-runs 30 --validation-runs 15 --output results/calibration_large.json
```

O objetivo é maximizar `balanced_accuracy`, evitando que a abundância de casos resilientes esconda erros na classe de colapso. Os pesos são escolhidos no treino e avaliados apenas depois em sementes de validação separadas.

## Limitação científica

A calibração é válida para a distribuição de cenários simulados, não para sistemas reais em geral. Antes de qualquer alegação de universalidade, é necessário validar em famílias externas e executar análise de sensibilidade.
