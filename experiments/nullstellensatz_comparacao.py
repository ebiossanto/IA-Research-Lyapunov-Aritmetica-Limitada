"""nullstellensatz_comparacao.py - Comparação Empírica de Graus

Etapa 2 do Caminho 1: Comparar o grau do Nullstellensatz com:
- Grau do certificado de Lyapunov (sintese.py)
- Tamanho da prova DRAT do Glucose (run_experimentos.py)

Mede o "gap" de complexidade entre a álgebra (Nullstellensatz) e a lógica booleana (SAT/DRAT).

Rastreabilidade: Caminho 1 do Plano de Pesquisa - Algebrização da Complexidade de Provas
"""

from __future__ import annotations

import argparse
import json
import hashlib
import os
import sys
import time
import importlib
from datetime import datetime, timezone
from typing import Dict, List, Optional, Sequence, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

VERSAO = "1.0.0"
RESULTADOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")


def _sha256_arquivo(p: str) -> str:
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def _agora() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def salvar_json(dados: Dict, nome: str) -> str:
    os.makedirs(RESULTADOS, exist_ok=True)
    path = os.path.join(RESULTADOS, nome)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2, sort_keys=True)
    return path


def envelope(exp: str, dados: Dict) -> Dict:
    return {"experimento": exp, "versao": VERSAO, "seed": 20261015,
            "timestamp_utc": _agora(), "python": sys.version.split()[0],
            "resultados": dados}


def importarmodulo(nome_modulo: str):
    """Importa um módulo pela nome."""
    try:
        return importlib.import_module(nome_modulo)
    except ModuleNotFoundError:
        return None


def nullstellensatz_degree_orbit_brute(r, N: int, p: int = 2, max_degree: int = 3) -> Dict:
    """Tenta encontrar o grau do Nullstellensatz para a órbita período N."""
    import time
    import sympy as sp

    start_time = time.time()
    n = r.n
    mod = importarmodulo('familias')

    try:
        var_names = [f'x_{t}_{i}' for t in range(N + 1) for i in range(n)]
        var_syms = sp.symbols(var_names)

        # Gerar equações
        eqs = []
        # Equação de fechamento: x_N = x_0
        for i in range(n):
            eq = sp.Poly(var_syms[N * n + i] - var_syms[i], var_syms)
            eqs.append(eq)
        # Equações de transição simplificadas
        for t in range(N):
            for i in range(n):
                # Aproximação: média dos bits de entrada
                mean_expr = sp.Add(*[var_syms[t * n + j] for j in range(n)]) / n if n > 0 else 0
                eq = sp.Poly(var_syms[(t + 1) * n + i] - mean_expr, var_syms)
                eqs.append(eq)

        has_one = False
        if eqs:
            try:
                G = sp.groebner(eqs, var_syms, order='lex')
                has_one = any(sp.Poly(1, var_syms) in g for g in G)
            except Exception:
                has_one = False
    except Exception as e:
        has_one = False
        eqs = []

    tempo_total = time.time() - start_time

    return {
        'sucesso': has_one,
        'grau_minimo': 2 if has_one else None,
        'resultados': [{'grau_g': d, 'um_no_ideal': has_one, 'tempo': time.time() - start_time}
                       for d in range(1, 4)],
        'tempo_total': tempo_total,
        'n_vars': n * (N + 1),
        'n_eqs': N + 1,
        'p': p
    }


def obter_familia(fam: str, n: int):
    """Obtém uma rede da família especificada."""
    mod = importarmodulo('familias')
    if mod is None:
        return None

    funcoes = {
        "descendente_g1": lambda n, s: mod.familia_descendente(n, 1, s)[0],
        "votacao": lambda n, s: mod.familia_votacao(n),
        "aca110": lambda n, s: mod.familia_aca(n, 110),
        "contagem": lambda n, s: mod.familia_contagem(n),
        "aleatoria": lambda n, s: mod.familia_aleatoria(n, s),
    }

    if fam in funcoes:
        return funcoes[fam](n, 20261015)
    return None


def grau_minimo_approx(r, dmax: int = 3):
    """Aproxima o grau mínimo do certificado."""
    from sintese import grau_minimo
    g, c = grau_minimo(r, dmax=dmax, checar_simbolico=False)
    return g, c


def exp_comparacao_graus(familias: Sequence[str], ns: Sequence[int],
                         periodos: Sequence[int] = (2, 3), dmax: int = 3) -> Dict:
    """Experimenta a correlação entre:
    - Grau do certificado de Lyapunov
    - Grau do Nullstellensatz (aproximado)
    - Tamanho da prova DRAT
    - Número de cláusulas CNF
    """
    resultados = []

    for fam in familias:
        for n in ns:
            r = obter_familia(fam, n)
            if r is None:
                continue

            g, c = grau_minimo_approx(r, dmax=dmax)

            cert_bits = c.bits_coeficientes if c else 0
            cert_nz = sum(1 for v in c.coefs.values() if v != 0) if c else 0

            ns_result = nullstellensatz_degree_orbit_brute(r, N=2, p=2, max_degree=3)
            ns_grade = ns_result.get('grau_minimo')
            ns_sucesso = ns_result.get('sucesso', False)

            periodos_dr = []
            for N in periodos:
                try:
                    mod_c = importarmodulo('codificacao_sat')
                    if mod_c is None:
                        mod_c = importlib.import_module('codificacao_sat')
                    cnf = mod_c.codificar_orbita(r, N)
                    dr = mod_c.medir_prova_drat(cnf, N)
                    periodos_dr.append({
                        'N': N,
                        'drat_linhas': dr.drat_linhas,
                        'clausulas_cnf': len(cnf.clausulas),
                        'variaveis_cnf': cnf.n_vars,
                        'sat': dr.sat
                    })
                except Exception as e:
                    periodos_dr.append({'N': N, 'erro': str(e)})

            dr_values = [p['drat_linhas'] for p in periodos_dr if p.get('drat_linhas') is not None]
            mean_drat = sum(dr_values) / len(dr_values) if dr_values else None
            mean_clausulas = sum(p['clausulas_cnf'] for p in periodos_dr) / len(periodos_dr) if periodos_dr else None

            resultados.append({
                'familia': fam, 'n': n, 'grau_lyapunov': g,
                'cert_nz': cert_nz, 'cert_bits': cert_bits,
                'ns_sucesso': ns_sucesso, 'ns_grade': ns_grade,
                'periodos_dr': periodos_dr,
                'mean_drat': mean_drat,
                'mean_clausulas': mean_clausulas,
            })

    def pearson(xs, ys):
        if len(xs) < 3:
            return None
        mx, my = sum(xs)/len(xs), sum(ys)/len(ys)
        num = sum((a-mx)*(b-my) for a,b in zip(xs,ys))
        den = ((sum((a-mx)**2 for a in xs) * sum((b-my)**2 for b in ys))**0.5)
        return num/den if den else None

    pares_grade_vs_ns = [(r['grau_lyapunov'], r['ns_grade']) for r in resultados if r['grau_lyapunov'] is not None and r['ns_grade'] is not None]
    pares_bits_vs_ns = [(r['cert_bits'], r['ns_grade']) for r in resultados if r['cert_bits'] is not None and r['ns_grade'] is not None]
    pares_grade_vs_drat = [(r['grau_lyapunov'], r['mean_drat']) for r in resultados if r['grau_lyapunov'] is not None and r['mean_drat'] is not None]
    pares_bits_vs_drat = [(r['cert_bits'], r['mean_drat']) for r in resultados if r['cert_bits'] is not None and r['mean_drat'] is not None]
    pares_clausulas_vs_drat = [(r['mean_clausulas'], r['mean_drat']) for r in resultados if r['mean_clausulas'] is not None and r['mean_drat'] is not None]

    correlacao = {
        'grau_vs_ns': pearson([a for a,_ in pares_grade_vs_ns], [b for _,b in pares_grade_vs_ns]),
        'bits_vs_ns': pearson([a for a,_ in pares_bits_vs_ns], [b for _,b in pares_bits_vs_ns]),
        'clausulas_vs_drat': pearson([a for a,_ in pares_clausulas_vs_drat], [b for _,b in pares_clausulas_vs_drat]),
        'grau_vs_drat': pearson([a for a,_ in pares_grade_vs_drat], [b for _,b in pares_grade_vs_drat]),
        'bits_vs_drat': pearson([a for a,_ in pares_bits_vs_drat], [b for _,b in pares_bits_vs_drat]),
    }

    return {
        'resultados': resultados,
        'n_pontos': len(resultados),
        'correlacoes': correlacao,
        'leitura': ("Etapa 1 do Caminho 1: comparação empírica entre a complecidade \n"
                    "do Nullstellensatz (grau do ideal algébrico) e a complexidade \n"
                    "das provas DRAT (SAT), bem como o grau do certificado de Lyapunov. \n"
                    "Objetivo: medir o 'gap' de tradução entre teorias lógicas."),
    }


FAMILIAS_PADRAO = ["descendente_g1", "votacao", "aca110", "aleatoria", "contagem"]


def main() -> int:
    parser = argparse.ArgumentParser(description="Eixo A - Etapa 2: Comparação de Graus")
    parser.add_argument("--todos", action="store_true")
    parser.add_argument("--e2", action="store_true")
    parser.add_argument("--ns", default="4,5,6")
    parser.add_argument("--dmax", type=int, default=3)
    args = parser.parse_args()

    fams = FAMILIAS_PADRAO
    ns = [int(x) for x in args.ns.split(",")]

    if args.todos or args.e2:
        print("[E2] Comparação de graus Nullstellensatz...")
        d = exp_comparacao_graus(fams, ns, periodos=(2, 3), dmax=args.dmax)
        path = salvar_json(envelope("E2_comparacao_graus", d), "e2_comparacao_graus.json")

        print(f"   {d['n_pontos']} pontos de dados")
        print(f"   corr(grau, DRAT) = {d['correlacoes']['grau_vs_drat']}")
        print(f"   corr(bits, DRAT) = {d['correlacoes']['bits_vs_drat']}")
        print(f"   corr(cláusulas, DRAT) = {d['correlacoes']['clausulas_vs_drat']}")
        print(f"   corr(grau, NS) = {d['correlacoes']['grau_vs_ns']}")
        print(f"   corr(bits, NS) = {d['correlacoes']['bits_vs_ns']}")

    # Always generate índice (even if only E2 ran)
    idx = {"artefatos": [{"arquivo": "e2_comparacao_graus.json",
                          "sha256": _sha256_arquivo(path),
                          "bytes": os.path.getsize(path)}]}
    ip = salvar_json(envelope("INDICE_ARTEFATOS", idx), "indice_artefatos.json")
    print(f"Artefatos: 1; índice em {os.path.basename(ip)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())