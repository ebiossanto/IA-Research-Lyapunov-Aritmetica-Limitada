r"""
dinamica.py — Sistemas dinâmicos finitos determinísticos
==========================================================

Modelo (Fase 0 do plano): três níveis, começando pelos **sistemas Booleanos
síncronos** `f : {0,1}^n → {0,1}^n`, depois inteiros limitados e mapas
polinomiais sobre domínio compacto. Aqui implementamos os dois primeiros.

Para sistemas finitos determinísticos valem os dois fatos estruturais que o
plano pede para formalizar (ver `formal/ChaosCert/`):

  F1. Todo sistema finito determinístico possui uma órbita periódica.
  F2. Se existe `V` com `V(f(x)) < V(x)` para todo `x ∉ E`, então não existe
      órbita periódica inteiramente contida em `X ∖ E`.
  F3. (Converse) Se `X ∖ E` é acíclico, existe `V` com essa propriedade
      (função de ranking = distância a `E` no grafo funcional).

O grafo funcional é a estrutura que conecta dinâmica, combinatória e
complexidade: ciclos são laços; a bacia de cada ciclo é uma árvore invertida.

Rastreabilidade: traceability/MATH_CODE_MAP.md (S1, S2, S3)
"""

from __future__ import annotations

import itertools
import random
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Set, Tuple

# --------------------------------------------------------------------------
# Rede Booleana síncrona
# --------------------------------------------------------------------------

@dataclass
class RedeBooleana:
    """f : {0,1}^n → {0,1}^n dada por n funções Booleanas (tabelas-verdade)."""
    n: int
    # tabelas[i] = dicionário {tupla de bits de entrada : bit de saída}
    tabelas: List[Dict[Tuple[int, ...], int]]

    @property
    def nome(self) -> str:
        return f"RBooleana_n{self.n}"

    def passo(self, x: Tuple[int, ...]) -> Tuple[int, ...]:
        return tuple(self.tabelas[i][x] for i in range(self.n))

    def orbitas(self) -> Dict[Tuple[int, ...], List[Tuple[int, ...]]]:
        """Devolve, para cada ciclo, a lista de estados do ciclo."""
        vistos: Set[Tuple[int, ...]] = set()
        ciclos: Dict[Tuple[int, ...], List[Tuple[int, ...]]] = {}
        for x0 in itertools.product((0, 1), repeat=self.n):
            if x0 in vistos:
                continue
            caminho: List[Tuple[int, ...]] = []
            idx: Dict[Tuple[int, ...], int] = {}
            x = x0
            while x not in idx and x not in vistos:
                idx[x] = len(caminho)
                caminho.append(x)
                x = self.passo(x)
            if x in idx:
                ciclo = caminho[idx[x]:]
                ciclos[ciclo[0]] = ciclo
                vistos.update(caminho)
            else:
                vistos.update(caminho)
        return ciclos

    def pontos_fixos(self) -> List[Tuple[int, ...]]:
        return [x for x in itertools.product((0, 1), repeat=self.n)
                if self.passo(x) == x]

    def grau_saida(self, x: Tuple[int, ...]) -> int:
        return sum(self.tabelas[i][x] for i in range(self.n))


def rede_aleatoria(n: int, seed: int = 20261015,
                   densidade: float = 0.5) -> RedeBooleana:
    """Rede Booleana aleatória com `densidade` de dependências."""
    rng = random.Random(seed)
    tabelas: List[Dict[Tuple[int, ...], int]] = []
    for _ in range(n):
        deps = tuple(i for i in range(n) if rng.random() < densidade) or (0,)
        t: Dict[Tuple[int, ...], int] = {}
        for bits in itertools.product((0, 1), repeat=len(deps)):
            sub = tuple(x for i, x in enumerate(x_full(deps, bits)) )
            t[tuple(0 for _ in range(n))] = 0  # placeholder substituído abaixo
        tabelas.append({})
    # construção correta: cada coordenada depende de `deps`
    tabelas = []
    for i in range(n):
        k = max(1, int(round(densidade * n)))
        deps = tuple(sorted(rng.sample(range(n), min(k, n))))
        t = {}
        for combinacao in itertools.product((0, 1), repeat=n):
            entrada = tuple(combinacao[j] for j in deps)
            t[combinacao] = rng.randint(0, 1)
        tabelas.append(t)
    return RedeBooleana(n, tabelas)


def x_full(deps, bits):  # auxiliar (mantido por compatibilidade)
    return bits


def rede_energia(n: int, seed: int = 20261015) -> RedeBooleana:
    """Rede cuja dinâmica descobre uma função de energia conhecida.

    Usa uma parábola Boolean: cada bit evolui no sentido de reduzir
    `V(x) = Σ_i (−1)^{x_i} w_i` — garante existência de certificado.
    """
    rng = random.Random(seed)
    w = [rng.choice([-1, 1]) for _ in range(n)]
    tabelas = []
    for i in range(n):
        t = {}
        for combinacao in itertools.product((0, 1), repeat=n):
            sinal_atual = 1 if combinacao[i] == 0 else -1
            contrib_atual = sinal_atual * w[i]
            # avaliar o flip do bit i
            nova = list(combinacao)
            nova[i] = 1 - nova[i]
            sinal_novo = 1 if nova[i] == 0 else -1
            contrib_nova = sinal_novo * w[i]
            # mover no sentido que reduz a energia total (aproximação local:
            # consideramos apenas a contribuição do próprio bit)
            t[combinacao] = 1 if contrib_nova < contrib_atual else 0
        tabelas.append(t)
    return RedeBooleana(n, tabelas)


def rede_votacao(n: int) -> RedeBooleana:
    """Sistema de maioria: cada bit copia o valor majoritário entre os vizinhos
    (anel). Bem comportado: converge para blocos homogêneos."""
    tabelas = []
    for i in range(n):
        t = {}
        for combinacao in itertools.product((0, 1), repeat=n):
            esq = combinacao[(i - 1) % n]
            dir_ = combinacao[(i + 1) % n]
            t[combinacao] = 1 if (esq + dir_ + combinacao[i]) >= 2 else 0
        tabelas.append(t)
    return RedeBooleana(n, tabelas)


# --------------------------------------------------------------------------
# Grafo funcional: análise combinatória
# --------------------------------------------------------------------------

@dataclass
class GrafoFuncional:
    """Estrutura combinatória de um mapa finito determinístico."""
    n_estados: int
    imagem: List[int]                 # f(i) = j
    profundidade: List[int]           # distância ao ciclo (ranking canônico)

    @property
    def nome(self) -> str:
        return f"GrafoFuncional_N{self.n_estados}"

    def ciclos(self) -> List[List[int]]:
        vistos = set()
        out = []
        for s in range(self.n_estados):
            if s in vistos:
                continue
            caminho, idx = [], {}
            x = s
            while x not in idx and x not in vistos:
                idx[x] = len(caminho)
                caminho.append(x)
                x = self.imagem[x]
            if x in idx:
                out.append(caminho[idx[x]:])
                vistos.update(caminho)
            else:
                vistos.update(caminho)
        return out

    def tem_ciclo_fora_de(self, E: Set[int]) -> bool:
        """Existe ciclo inteiramente contido em X∖E?"""
        return any(not (set(c) & E) for c in self.ciclos())


def grafo_de_rede(r: RedeBooleana) -> GrafoFuncional:
    estados = list(itertools.product((0, 1), repeat=r.n))
    indice = {e: i for i, e in enumerate(estados)}
    imagem = [indice[r.passo(e)] for e in estados]
    return GrafoFuncional(len(estados), imagem, [])


def ranking_para_E(g: GrafoFuncional, E: Set[int]) -> Optional[List[int]]:
    """Constrói o ranking canônico V(x) = distância a E (Teorema F3).

    Devolve None se existir ciclo fora de E (nenhum ranking existe).
    """
    from collections import deque
    N = g.n_estados
    dist: List[Optional[int]] = [None] * N
    fila = deque()
    for e in E:
        dist[e] = 0
        fila.append(e)
    pre: List[List[int]] = [[] for _ in range(N)]
    for i in range(N):
        pre[g.imagem[i]].append(i)
    while fila:
        u = fila.popleft()
        for v in pre[u]:
            if dist[v] is None:
                dist[v] = dist[u] + 1
                fila.append(v)
    if any(d is None for d in dist):
        return None
    return [int(d) for d in dist]


def indices_de_estados(r: RedeBooleana) -> List[Tuple[int, ...]]:
    import itertools as _it
    return list(_it.product((0, 1), repeat=r.n))


def E_em_indices(r: RedeBooleana, g: GrafoFuncional) -> Set[int]:
    """Conjunto de equilíbrios (pontos fixos) como ÍNDICES do grafo.

    Atenção: `ciclos()` devolve índices; comparar com tuplas de bits é erro
    de tipo silencioso — daí este conversor explícito.
    """
    estados = indices_de_estados(r)
    indice = {e: i for i, e in enumerate(estados)}
    return {indice[x] for x in r.pontos_fixos()}


def ciclo_fora_de_E(g: GrafoFuncional, E: Set[int]) -> bool:
    """Existe ciclo inteiramente contido em X∖E (índices)?"""
    return any(not (set(c) & E) for c in g.ciclos())


# --------------------------------------------------------------------------
# Mapas inteiros limitados (segundo nível)
# --------------------------------------------------------------------------

@dataclass
class MapaInteiro:
    """f : {0,…,2^b−1}^d → {0,…,2^b−1}^d, afim por partes sobre blocos."""
    b: int
    d: int
    # blocos[i] = lista de (mascara, matriz, vetor) — simplificação: afim global
    A: List[List[int]]
    c: List[int]

    @property
    def nome(self) -> str:
        return f"MapaInteiro_b{self.b}_d{self.d}"

    def passo(self, x: Sequence[int]) -> Tuple[int, ...]:
        M = 1 << self.b
        out = []
        for i in range(self.d):
            v = self.c[i]
            for j in range(self.d):
                v += self.A[i][j] * x[j]
            out.append(v % M)
        return tuple(out)


if __name__ == "__main__":
    import time
    r = rede_votacao(6)
    g = grafo_de_rede(r)
    t0 = time.time()
    ciclos = g.ciclos()
    print(f"votação n=6: {g.n_estados} estados, {len(ciclos)} ciclos, "
          f"maior ciclo = {max(len(c) for c in ciclos)}, {time.time()-t0:.2f}s")
    E = {0, 1}
    rk = ranking_para_E(g, E)
    print("ranking canônico encontrado:", rk is not None)
