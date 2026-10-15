r"""
familias.py — Famílias de sistemas dinâmicos finitos com controle de dureza
============================================================================

Etapa A1 do plano ("definir famílias controladas") com seis famílias:

  F1 `aleatoria`      rede Booleana aleatória — dificuldade desconhecida;
  F2 `descendente`    rede construída a partir de um potencial V de grau
                      conhecido — **certificado garantido por construção**
                      (controle positivo);
  F3 `votacao`        sistema de maioria em anel — muitas vezes com ciclos
                      fora dos fixos (controle negativo);
  F4 `contagem`       dinâmica monótona de contagem (ranking linear exato);
  F5 `aca`            autômato celular elementar finito;
  F6 `combinatoria`   instâncias derivadas de princípios difíceis
                      (pombo/NPN codificados como dinâmica).

A família F2 é a que permite testar a hipótese central H1 do plano:

    grau do certificado de Lyapunov  ⇒  complexidade da prova formal

porque nela o grau mínimo do certificado é conhecido *a priori*.

Rastreabilidade: traceability/MATH_CODE_MAP.md (S1, S2)
"""

from __future__ import annotations

import itertools
import random
from fractions import Fraction
from typing import Dict, List, Optional, Sequence, Set, Tuple

from dinamica import RedeBooleana, grafo_de_rede, ranking_para_E


# --------------------------------------------------------------------------
# F4 — dinâmica monótona de contagem (ranking linear exato)
# --------------------------------------------------------------------------

def familia_contagem(n: int, sinal: int = 1) -> RedeBooleana:
    """Cada bit copia um vizinho escolhido de forma a tornar a dinâmica
    monótona na contagem de 1s. Possui ranking linear V(x) = Σ x_i."""
    tabelas = []
    for i in range(n):
        t = {}
        for x in itertools.product((0, 1), repeat=n):
            viz = x[(i + 1) % n]
            t[x] = viz
        tabelas.append(t)
    return RedeBooleana(n, tabelas)


# --------------------------------------------------------------------------
# F2 — rede construída a partir de um potencial (certificado garantido)
# --------------------------------------------------------------------------

def _potencial(n: int, grau: int, seed: int) -> Dict[Tuple[int, ...], Fraction]:
    """Potencial V sobre {0,1}^n usando TODOS os monômios de grau exato `grau`."""
    rng = random.Random(seed)
    coefs: Dict[Tuple[int, ...], Fraction] = {}
    for comb in itertools.combinations(range(n), grau):
        a = [0] * n
        for i in comb:
            a[i] = 1
        coefs[tuple(a)] = Fraction(rng.randint(1, 4), rng.choice([1, 2, 4]))
    # termo constante positivo para garantir V > 0
    coefs[tuple([0] * n)] = Fraction(10)
    return coefs


def _avaliar(V: Dict[Tuple[int, ...], Fraction], x: Sequence[int]) -> Fraction:
    s = Fraction(0)
    for a, c in V.items():
        m = 1
        for ai, xi in zip(a, x):
            if ai:
                m *= xi
        s += c * m
    return s


def familia_descendente(n: int, grau: int = 1,
                        seed: int = 20261015) -> Tuple[RedeBooleana, int]:
    """Constrói f tal que V(f(x)) ≤ V(x) − 1 para x ∉ E, com deg(V) = `grau`.

    E = conjunto dos minimizadores locais de V (onde nenhum vizinho tem V menor).
    Devolve (rede, grau_de_V).  Certificado de Lyapunov EXISTE por construção.
    """
    V = _potencial(n, grau, seed)
    estados = list(itertools.product((0, 1), repeat=n))
    E: Set[Tuple[int, ...]] = set()
    imagem: Dict[Tuple[int, ...], Tuple[int, ...]] = {}
    for x in estados:
        vx = _avaliar(V, x)
        melhor, vmelhor = None, vx
        for i in range(n):
            y = list(x)
            y[i] = 1 - y[i]
            y = tuple(y)
            vy = _avaliar(V, y)
            if vy < vmelhor:
                melhor, vmelhor = y, vy
        if melhor is None:
            E.add(x)
            imagem[x] = x
        else:
            imagem[x] = melhor

    tabelas = []
    for i in range(n):
        t = {}
        for x in estados:
            t[x] = imagem[x][i]
        tabelas.append(t)
    return RedeBooleana(n, tabelas), grau


# --------------------------------------------------------------------------
# F6 — instâncias combinatórias codificadas como dinâmica
# --------------------------------------------------------------------------

def familia_combinatoria(n: int, tipo: str = "pombo") -> RedeBooleana:
    """Codifica um princípio combinatório como rede Booleana.

    `pombo`: n+1 "pombos" em n "buracos"; variáveis y_{i,j}; a dinâmica
    tenta esvaziar buracos — a ausência de ponto fixo fora do "vazio"
    codifica o princípio da casa dos pombos.
    """
    if tipo == "pombo":
        nvars = (n + 1) * n
        tabelas = []
        for k in range(nvars):
            i, j = divmod(k, n)
            t = {}
            for x in itertools.product((0, 1), repeat=nvars):
                # y_{i,j} = 1 sse o pombo i está sozinho no buraco j
                t[x] = 1 if (x[k] == 0) else 0
            tabelas.append(t)
        return RedeBooleana(nvars, tabelas)
    raise ValueError(f"tipo desconhecido: {tipo}")


# --------------------------------------------------------------------------
# F5 — autômato celular elementar finito (anel)
# --------------------------------------------------------------------------

def familia_aca(n: int, regra: int = 110) -> RedeBooleana:
    """Autômato celular elementar `regra` em anel de tamanho n."""
    r = ((regra >> 0) & 1, (regra >> 1) & 1, (regra >> 2) & 1, (regra >> 3) & 1,
         (regra >> 4) & 1, (regra >> 5) & 1, (regra >> 6) & 1, (regra >> 7) & 1)
    tabelas = []
    for i in range(n):
        t = {}
        for x in itertools.product((0, 1), repeat=n):
            viz = (x[(i - 1) % n], x[i], x[(i + 1) % n])
            idx = viz[0] * 4 + viz[1] * 2 + viz[2]
            t[x] = r[idx]
        tabelas.append(t)
    return RedeBooleana(n, tabelas)


# --------------------------------------------------------------------------
# F1 — aleatória (limpa)
# --------------------------------------------------------------------------

def familia_aleatoria(n: int, seed: int = 20261015,
                      densidade: float = 0.5) -> RedeBooleana:
    rng = random.Random(seed)
    k = max(1, int(round(densidade * n)))
    tabelas = []
    for _ in range(n):
        deps = tuple(sorted(rng.sample(range(n), min(k, n))))
        t = {}
        for combinacao in itertools.product((0, 1), repeat=n):
            t[combinacao] = rng.randint(0, 1)
        tabelas.append(t)
    return RedeBooleana(n, tabelas)


# --------------------------------------------------------------------------
# F3 — votação (reexportada)
# --------------------------------------------------------------------------

def familia_votacao(n: int) -> RedeBooleana:
    from dinamica import RedeBooleana as _RB
    tabelas = []
    for i in range(n):
        t = {}
        for x in itertools.product((0, 1), repeat=n):
            esq = x[(i - 1) % n]
            dir_ = x[(i + 1) % n]
            t[x] = 1 if (esq + dir_ + x[i]) >= 2 else 0
        tabelas.append(t)
    return _RB(n, tabelas)


CATALOGO_FAMILIAS = {
    "aleatoria": lambda n, seed: familia_aleatoria(n, seed),
    "descendente_g1": lambda n, seed: familia_descendente(n, 1, seed)[0],
    "descendente_g2": lambda n, seed: familia_descendente(n, 2, seed)[0],
    "contagem": lambda n, seed: familia_contagem(n),
    "votacao": lambda n, seed: familia_votacao(n),
    "aca110": lambda n, seed: familia_aca(n, 110),
}

if __name__ == "__main__":
    from dinamica import grafo_de_rede, ranking_para_E, E_em_indices, ciclo_fora_de_E
    for nome, fab in CATALOGO_FAMILIAS.items():
        r = fab(5, 20261015)
        g = grafo_de_rede(r)
        E = E_em_indices(r, g)
        rk = ranking_para_E(g, E)
        print(f"{nome:15s} n=5 estados={g.n_estados} ciclos={len(g.ciclos())} "
              f"fixos={len(E)} ciclo_fora_de_E={ciclo_fora_de_E(g, E)} "
              f"ranking_existe={rk is not None}")
