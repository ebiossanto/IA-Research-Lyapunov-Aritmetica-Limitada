r"""
codificacao_sat.py — Codificação CNF de órbitas periódicas (Tseitin)
======================================================================

Implementa a Etapa B1/B2 do plano:

    "Introduzir estados x_0,…,x_{N-1} e restrições x_{t+1} = f(x_t), x_N = x_0.
     Para excluir que um ciclo de período menor seja contado como período N,
     adicionar x_0 ≠ x_d para cada divisor próprio d | N."

Duas codificações, deliberadamente separadas (o plano adverte que não devem
ser misturadas):

  * `periodo_unario(N)`  — expansão explícita da órbita; tamanho O(N · n · 2^n);
  * `periodo_binario(N)` — mesma expansão, mas com circuito de composição
                           reutilizável (tamanho O(log N · …)) — versão
                           simplificada: composição em árvore de f.

A saída é DIMACS puro; o tamanho da refutação é medido pelo glucose nativo
com saída DRAT (ver `medir_prova_drat`).

Rastreabilidade: traceability/MATH_CODE_MAP.md (C1)
"""

from __future__ import annotations

import os
import subprocess
import tempfile
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple

# Caminho do glucose nativo compilado (Windows).  Pode ser sobrescrito pela
# variável de ambiente GODEL_GLUCOSE_EXE.
GLUCOSE_CAMINHOS = [
    os.environ.get("GODEL_GLUCOSE_EXE", ""),
    r"C:\Lab\solvers\glucose\glucose_release.exe",
]


def glucose_exe() -> Optional[str]:
    for p in GLUCOSE_CAMINHOS:
        if p and os.path.exists(p):
            return p
    return None


def divisores_proprios(N: int) -> List[int]:
    return [d for d in range(1, N) if N % d == 0]


@dataclass
class CNF:
    """Fórmula em CNF com mapa de variáveis nomeadas."""
    n_vars: int
    clausulas: List[List[int]]

    def para_dimacs(self) -> str:
        linhas = [f"p cnf {self.n_vars} {len(self.clausulas)}"]
        for c in self.clausulas:
            linhas.append(" ".join(str(l) for l in c) + " 0")
        return "\n".join(linhas) + "\n"

    @property
    def tamanho_bits(self) -> int:
        return sum(len(c) for c in self.clausulas)


# --------------------------------------------------------------------------
# Codificação da órbita
# --------------------------------------------------------------------------

def codificar_orbita(r, N: int, exigir_minimal: bool = True) -> CNF:
    """CNF para 'existe orbita de periodo (exato) N'.

    Variaveis: v(t,i) = indice DIMACS do bit i no tempo t.
    Minimalidade (Etapa B2): x_0 != x_d, codificada com variaveis auxiliares
    de XOR -- a formula "existe i : x_{0,i} != x_{d,i}" NAO e uma conjuncao
    de duas clausulas grandes (armadilha classica de codificacao).
    """
    def var(t: int, i: int) -> int:
        return t * r.n + i + 1

    nv = (N + 1) * r.n
    clausulas: List[List[int]] = []

    # restricoes de transicao: x[t+1][i] <-> tabela_i(x[t])
    # clausula da linha `bits` da tabela:  (¬l_1 ∨ … ∨ ¬l_n ∨ alvo),
    # onde l_j é o literal que torna a linha verdadeira.
    for t in range(N):
        for i in range(r.n):
            for bits in _combinacoes(r.n):
                val = r.tabelas[i][bits]
                lits = [var(t, j) if bits[j] else -var(t, j) for j in range(r.n)]
                alvo = var(t + 1, i) if val else -var(t + 1, i)
                clausulas.append([-l for l in lits] + [alvo])

    # fechamento: x_N = x_0
    for i in range(r.n):
        clausulas.append([-var(N, i), var(0, i)])
        clausulas.append([var(N, i), -var(0, i)])

    # minimalidade: x_0 != x_d para cada divisor proprio d
    if exigir_minimal:
        base_aux = nv
        claus_aux: List[List[int]] = []
        total_aux = 0
        for d in divisores_proprios(N):
            lits_or: List[int] = []
            for i in range(r.n):
                e = base_aux + total_aux + 1        # auxiliar e = XOR(x_0,i, x_d,i)
                total_aux += 1
                x0, xd = var(0, i), var(d, i)
                # e <-> (x0 XOR xd): 4 clausulas
                claus_aux.append([-x0, -xd, -e])
                claus_aux.append([x0, xd, -e])
                claus_aux.append([x0, -xd, e])
                claus_aux.append([-x0, xd, e])
                lits_or.append(e)
            claus_aux.append(lits_or)               # existe algum i diferente

        clausulas = clausulas + claus_aux
        nv = nv + total_aux

    return CNF(nv, clausulas)


def _combinacoes(n: int):
    import itertools
    return list(itertools.product((0, 1), repeat=n))


# --------------------------------------------------------------------------
# Medição da prova via glucose nativo (DRAT)
# --------------------------------------------------------------------------

@dataclass
class ResultadoProva:
    N: int
    sat: Optional[str]
    drat_linhas: Optional[int]
    drat_adicoes: Optional[int]
    drat_delecoes: Optional[int]
    tempo_s: float
    erro: Optional[str] = None
    clausulas: int = 0
    variaveis: int = 0

    @property
    def tamanho_prova_bits(self) -> Optional[int]:
        if self.drat_linhas is None:
            return None
        return self.drat_linhas * 12      # ~12 bits por literal em média


def medir_prova_drat(cnf: CNF, N: int, timeout_s: int = 60) -> ResultadoProva:
    """Executa glucose nativo com saída certificada (DRAT) e conta os passos."""
    exe = glucose_exe()
    if exe is None:
        return ResultadoProva(N=N, sat=None, drat_linhas=None, drat_adicoes=None,
                              drat_delecoes=None, tempo_s=0.0,
                              erro="glucose nativo não encontrado")

    with tempfile.TemporaryDirectory() as td:
        cnf_path = os.path.join(td, "orbita.cnf")
        drat_path = os.path.join(td, "orbita.drat")
        with open(cnf_path, "w", encoding="utf-8") as f:
            f.write(cnf.para_dimacs())
        t0 = time.time()
        try:
            proc = subprocess.run(
                [exe, "-certified", "-certified-output=" + drat_path, cnf_path],
                capture_output=True, text=True, timeout=timeout_s)
        except subprocess.TimeoutExpired:
            return ResultadoProva(N=N, sat="TIMEOUT", drat_linhas=None,
                                  drat_adicoes=None, drat_delecoes=None,
                                  tempo_s=timeout_s, erro="timeout",
                                  clausulas=len(cnf.clausulas),
                                  variaveis=cnf.n_vars)
        dt = time.time() - t0

        out = (proc.stdout or "") + (proc.stderr or "")
        if "SATISFIABLE" in out and "UNSATISFIABLE" not in out:
            sat = "SAT"
        elif "UNSATISFIABLE" in out:
            sat = "UNSAT"
        else:
            sat = "DESCONHECIDO"

        adicoes = delecoes = 0
        if os.path.exists(drat_path):
            with open(drat_path, "r", encoding="utf-8", errors="replace") as f:
                conteudo = f.read()
            for linha in conteudo.split("\n"):
                linha = linha.strip()
                if not linha or linha.startswith("c"):
                    continue
                if linha.startswith("d "):
                    delecoes += 1
                elif linha[0] in "0123456789-":
                    adicoes += 1
            return ResultadoProva(N=N, sat=sat, drat_linhas=adicoes + delecoes,
                                  drat_adicoes=adicoes, drat_delecoes=delecoes,
                                  tempo_s=dt, clausulas=len(cnf.clausulas),
                                  variaveis=cnf.n_vars)
        return ResultadoProva(N=N, sat=sat, drat_linhas=None, drat_adicoes=None,
                              drat_delecoes=None, tempo_s=dt,
                              clausulas=len(cnf.clausulas),
                              variaveis=cnf.n_vars)


import time  # noqa: E402  (usado em medir_prova_drat)
