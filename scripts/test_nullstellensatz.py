import sys
sys.path.insert(0, 'experiments')
from families import familia_descendente
from codificacao_sat import codificar_orbita
import itertools

print("=== Teste Nullstellensatz para órbitas pequenas ===")

r, _ = familia_descendente(3, 1, 20261015)

for N in [2, 3]:
    print(f"\nRede desc_g1, N={N}:")
    
    # Testar usando a codificação CNF (já funciona)
    cnf = codificar_orbita(r, N)
    print(f"  CNF: {len(cnf.clausulas)} cláusulas, {cnf.n_vars} variáveis")
    
    # Tentar o nullstellensatz (simplificado)
    # Vamos apenas verificar estrutura
    n = r.n
    N_val = N
    total_vars = n * (N_val + 1)
    print(f"  Total de variáveis no ideal: {total_vars} (n*(N+1) = {n} * {N_val+1})")
    print(f"  Total de equações: {N_val + 1}")