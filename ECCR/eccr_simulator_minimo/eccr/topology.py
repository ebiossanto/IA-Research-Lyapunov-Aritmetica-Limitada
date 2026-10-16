from __future__ import annotations
import math
import random
from typing import List, Set

Adjacency = List[Set[int]]

def _empty(n: int) -> Adjacency:
    return [set() for _ in range(n)]

def _link(g: Adjacency, a: int, b: int) -> None:
    if a != b:
        g[a].add(b); g[b].add(a)

def grid_graph(n: int) -> Adjacency:
    """Grade aproximadamente quadrada, truncada em n nós."""
    g = _empty(n)
    width = math.ceil(math.sqrt(n))
    for i in range(n):
        row, col = divmod(i, width)
        right, down = i + 1, i + width
        if right < n and col + 1 < width: _link(g, i, right)
        if down < n: _link(g, i, down)
    return g

def random_graph(n: int, p: float, rng: random.Random) -> Adjacency:
    g = _empty(n)
    for i in range(n):
        for j in range(i + 1, n):
            if rng.random() < p: _link(g, i, j)
    _ensure_connected_chain(g)
    return g

def modular_graph(n: int, modules: int, p_in: float, p_out: float,
                  rng: random.Random) -> Adjacency:
    g = _empty(n)
    labels = [min(modules - 1, (i * modules) // n) for i in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            p = p_in if labels[i] == labels[j] else p_out
            if rng.random() < p: _link(g, i, j)
    _ensure_connected_chain(g)
    return g

def _ensure_connected_chain(g: Adjacency) -> None:
    # Garante que não haja ilhas, sem exigir biblioteca externa.
    for i in range(len(g) - 1):
        if not g[i]: _link(g, i, i + 1)
    if g and not g[-1]: _link(g, len(g) - 1, len(g) - 2)

def build_topology(kind: str, n: int, p: float, modules: int,
                   p_out: float, rng: random.Random) -> Adjacency:
    if kind == "grid": return grid_graph(n)
    if kind == "random": return random_graph(n, p, rng)
    if kind == "modular": return modular_graph(n, modules, p, p_out, rng)
    raise ValueError(f"Topologia desconhecida: {kind}")
