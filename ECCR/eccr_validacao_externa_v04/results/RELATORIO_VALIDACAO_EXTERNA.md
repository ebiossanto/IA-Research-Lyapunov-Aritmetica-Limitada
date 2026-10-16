# Validação externa por famílias

## Protocolo
- Treino: topologias random e modular.
- Família totalmente retida: grid.
- Sementes de treino e teste separadas por deslocamento de 20.000.000.
- Seleção: 160 candidatos, 3 réplicas por cenário no treino.
- Teste externo: 3 réplicas por cenário grid.

## Resultado
- Tamanho do treino: 1047
- Tamanho externo: 453
- Acurácia balanceada externa: 0.998106
- Acurácia externa: 0.997792
- Sensibilidade resiliente: 1.000000
- Especificidade de colapso: 0.996212
- Matriz: TP=189, TN=263, FP=1, FN=0

## Comparador com pesos padrão
- Acurácia balanceada: 0.984127
- Acurácia: 0.986755

## Limitação
Esta é uma validação externa estrutural dentro do gerador ECCR. A grade não participou do ajuste, mas compartilha as mesmas leis gerais de dano e adaptação. Portanto, o teste mede transferência entre famílias topológicas, não transferência para dados reais.
