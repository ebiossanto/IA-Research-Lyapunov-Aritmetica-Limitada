import sys
sys.path.insert(0, 'experiments')
from families import familia_descendente
from codificacao_sat import codificar_orbita
import itertools

r, _ = familia_descendente(3, 1, 20261015)
cnf = codificar_orbita(r, 2)
x0 = (0, 1, 0)
lits = [(j + 1) if b else -(j + 1) for j, b in enumerate(x0)]
antecedente = [-l for l in lits]
print('x0:', x0)
print('lits:', lits)
print('antecedente:', antecedente)
print('r.n:', r.n)
print('cnf.clausulas count:', len(cnf.clausulas))
found = False
for c in cnf.clausulas:
    if c[:r.n] == antecedente and len(c) == r.n + 1:
        print('FOUND:', c, 'alvo:', c[-1])
        val = r.tabelas[0][x0]
        print('val:', val)
        literal_esperado = (2 if val else -2)
        print('esperado:', literal_esperado)
        print('match:', c[-1] == literal_esperado)
        found = True
if not found:
    print('not found')