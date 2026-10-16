# Simulador ECCR mínimo

Protótipo reprodutível para estudar **Emergência, Causalidade, Cascatas e Resiliência** em redes discretas.

## O que está implementado

- topologias `grid`, `random` e `modular`;
- perturbações `random`, `targeted` e `correlated`;
- saúde por nó no intervalo `[0,1]`;
- propagação local de dano;
- adaptação local com atraso, custo e orçamento finito;
- registro completo de eventos;
- estimativas de `lambda_damage`, `lambda_adapt` e `R_star`;
- área de perda funcional, instante de colapso, concentração de dano e recuperação;
- Monte Carlo e busca de contraexemplos ao limiar `R_star = 1`;
- testes automatizados usando apenas a biblioteca padrão.

## Modelo inicial

A medida experimental é:

```text
R_star = lambda_adapt / lambda_damage
```

Ela é uma **hipótese operacional**, não uma lei universal. O simulador inclui uma busca explícita por casos em que:

- `R_star > 1` e o sistema colapsa;
- `R_star <= 1` e o sistema não colapsa.

## Executar sem instalar

Na raiz do projeto:

```bash
python -m unittest discover -s tests -v
python -m eccr.cli --mode single --output results/single.json
python -m eccr.cli --mode monte-carlo --runs 30 --output results/monte_carlo.json
python -m eccr.cli --mode counterexamples --runs 10 --output results/counterexamples.json
```

## Instalação opcional

```bash
python -m pip install -e .
eccr --mode single
```

## Uso pela API

```python
from eccr import SimulationConfig, ECCRSimulation

config = SimulationConfig(
    topology="modular",
    damage_mode="correlated",
    nodes=100,
    steps=200,
    seed=42,
)
result = ECCRSimulation(config).run()
print(result.summary)
result.save_json("results/run.json")
```

## Interpretação cautelosa

`lambda_damage` e `lambda_adapt` são médias observadas da perda e recuperação de saúde por nó e por passo. Elas não representam automaticamente taxas causais. Para inferência causal, serão necessários experimentos pareados, intervenções controladas e comparação entre cenários com as mesmas sementes.

## Próximas extensões

1. pares contrafactuais com common random numbers;
2. observabilidade parcial;
3. topologia dinâmica;
4. aprendizagem de políticas locais;
5. exportação CSV/Parquet;
6. gráficos e painel;
7. integração com Sylva P0 e envelopes NCAP.
