r"""
lp_exato.py — Simplex exato em aritmética racional (Fase I + Fase II)
======================================================================

Motivação (Etapa A2 do plano):

    "A saída numérica de um otimizador semidefinado não será aceita como
     prova. O pipeline deverá: encontrar coeficientes em ponto flutuante;
     racionalizar os coeficientes; reconstruir um certificado exato;
     verificar simbolicamente."

Este módulo **elimina a etapa de racionalização**: o solvedor trabalha
direto em `Fraction`, de modo que o certificado produzido já é exato —
não há erro de arredondamento em nenhum ponto da cadeia.

Resolve

    max  custo·c     sujeito a   A c ≤ b ,   c ∈ ℚ^m livre

por simplex em tableau com:
  * variáveis livres decompostas em parte positiva e negativa;
  * **Fase I** com variáveis artificiais (necessária quando b tem entradas
    negativas — note que inverter o sinal de uma desigualdade `≤` a inverte);
  * **Fase II** com a otimização real;
  * colunas artificiais proibidas de entrar após a Fase I;
  * regra de Bland (garante terminação sem ciclagem);
  * aritmética exata (`fractions.Fraction`).

Verificador independente: `verificar(A, b, x)` confere `A x ≤ b` sem usar o
solvedor — base da "checagem independente" exigida pelo plano.

Rastreabilidade: traceability/MATH_CODE_MAP.md (E1)
"""

from __future__ import annotations

from fractions import Fraction
from typing import List, Optional, Sequence, Set

ZERO = Fraction(0)
ONE = Fraction(1)


class Inviavel(Exception):
    """O sistema de restrições não admite solução."""


class Ilimitado(Exception):
    """O problema é ilimitado."""


# --------------------------------------------------------------------------
# Simplex em tableau com linha de objetivo explícita
# --------------------------------------------------------------------------

def _simplex(tableau: List[List[Fraction]], basicas: List[int], ncol: int,
             custo: List[Fraction], proibidas: Optional[Set[int]] = None,
             max_iter: int = 100000) -> List[Fraction]:
    """Maximiza `custo·x` no tableau dado.

    `tableau` tem ncol colunas de variáveis + 1 coluna de RHS.
    `basicas[i]` é o índice da variável básica da linha i.
    `proibidas` = colunas que nunca podem entrar na base.
    """
    proibidas = proibidas or set()
    m = len(tableau)

    # linha de objetivo: z[j] = custo reduzido; z[-1] = valor corrente
    # (inicializada de forma consistente com a BASE inicial, que pode ter
    #  variáveis de custo não-nulo — essencial na Fase I)
    z = [ZERO] * (ncol + 1)
    for j in range(ncol):
        acc = Fraction(custo[j])
        for i in range(m):
            bi = basicas[i]
            if bi < ncol and custo[bi] != 0:
                acc -= custo[bi] * tableau[i][j]
        z[j] = acc
    z[-1] = sum((custo[basicas[i]] if basicas[i] < ncol else ZERO) * tableau[i][-1]
                for i in range(m))

    it = 0
    while True:
        it += 1
        if it > max_iter:
            raise Inviavel("limite de iterações excedido")

        entering = None
        for j in range(ncol):
            if j not in proibidas and z[j] > 0:
                entering = j
                break
        if entering is None:
            break

        leaving, melhor = None, None
        for i in range(m):
            a = tableau[i][entering]
            if a > 0:
                r = tableau[i][-1] / a
                if (melhor is None or r < melhor
                        or (r == melhor and basicas[i] < basicas[leaving])):
                    melhor, leaving = r, i
        if leaving is None:
            raise Ilimitado("objetivo ilimitado")

        piv = tableau[leaving][entering]
        tableau[leaving] = [v / piv for v in tableau[leaving]]
        for i in range(m):
            if i != leaving:
                f = tableau[i][entering]
                if f != 0:
                    tableau[i] = [a - f * b for a, b in zip(tableau[i], tableau[leaving])]
        fz = z[entering]
        if fz != 0:
            z = [a - fz * b for a, b in zip(z, tableau[leaving])]
        basicas[leaving] = entering

    sol = [ZERO] * ncol
    for i, bi in enumerate(basicas):
        if bi < ncol:
            sol[bi] = tableau[i][-1]
    return sol


# --------------------------------------------------------------------------
# Interface de viabilidade / otimização
# --------------------------------------------------------------------------

def viavel(A: Sequence[Sequence[Fraction]], b: Sequence[Fraction],
           custo: Optional[Sequence[Fraction]] = None
           ) -> Optional[List[Fraction]]:
    """Devolve `x` com `A x ≤ b` (maximizando `custo·x` se dado), ou None.

    Implementa Fase I (artificiais) + Fase II, tudo em aritmética exata.
    """
    m = len(A)
    if m == 0:
        return [ZERO] * (len(A[0]) if A else 0)
    n = len(A[0])

    A = [[Fraction(v) for v in row] for row in A]
    b = [Fraction(v) for v in b]

    # layout: x⁺(n) | x⁻(n) | folgas(m) | artificiais(m) | RHS
    ncol = 2 * n + 2 * m
    col_art = set(range(2 * n + m, 2 * n + 2 * m))

    tableau: List[List[Fraction]] = []
    basicas: List[int] = []
    for i in range(m):
        row = [ZERO] * (ncol + 1)
        for j in range(n):
            row[j] = A[i][j]          # x⁺
            row[n + j] = -A[i][j]     # x⁻
        row[2 * n + i] = ONE          # folga
        row[-1] = b[i]
        if b[i] >= 0:
            basicas.append(2 * n + i)
        else:
            # RHS negativo: −(linha) para tornar o RHS positivo, com artificial
            row = [-v for v in row]
            row[2 * n + i] = -ONE
            row[2 * n + m + i] = ONE
            row[-1] = -b[i]
            basicas.append(2 * n + m + i)
        tableau.append(row)

    # ---------- Fase I: minimiza Σ artificiais ----------
    custo1 = [ZERO] * ncol
    for c in col_art:
        custo1[c] = -ONE
    _simplex(tableau, basicas, ncol, custo1, proibidas=set())

    soma_art = sum(tableau[i][-1] for i, bi in enumerate(basicas)
                   if bi in col_art)
    if soma_art != 0:
        return None                    # inviável

    # ---------- Fase II ----------
    custo2 = [ZERO] * ncol
    if custo is not None:
        for j in range(n):
            custo2[j] = Fraction(custo[j])
            custo2[n + j] = -Fraction(custo[j])

    sol_full = _simplex(tableau, basicas, ncol, custo2, proibidas=col_art)
    return [sol_full[j] - sol_full[n + j] for j in range(n)]


def verificar(A: Sequence[Sequence[Fraction]], b: Sequence[Fraction],
              x: Sequence[Fraction]) -> bool:
    """Verificador INDEPENDENTE: confere `A x ≤ b` exatamente."""
    for row, bb in zip(A, b):
        s = sum(Fraction(a) * Fraction(xi) for a, xi in zip(row, x))
        if s > Fraction(bb):
            return False
    return True
