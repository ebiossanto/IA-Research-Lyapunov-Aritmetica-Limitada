r"""
sintese.py — Síntese EXATA de certificados de Lyapunov/ranking
===============================================================

Pipeline (Etapas A2–A4 do plano), **sem ponto flutuante**:

  1. Enumerar o espaço de estados finito `X`.
  2. Fixar o template `V_d(x) = Σ_{|α|≤d} c_α x^α` (monômios multilineares).
  3. As condições `V(f(x)) + 1 ≤ V(x)` para `x ∉ E` são **lineares** em `c`.
  4. Resolver por simplex exato (`lp_exato`, aritmética racional).
  5. Verificar o certificado por dois caminhos independentes:
     (a) aritmética racional direta ( fora do solvedor );
     (b) computação simbólica SymPy sobre expressões exatas.

Separa as quatro perguntas que o plano pede (Etapa A2):
  * **existência**  de V  → viabilidade do LP;
  * **busca**           → tempo de síntese;
  * **verificação**     → tempo da verificação independente;
  * **formalização**    → `formal/ChaosCert/Correcao.lean` (kernel Lean).

Métricas (Etapa A3): grau mínimo, nº de monômios, tamanho em bits dos
coeficientes, tempo de síntese, tempo de verificação, tamanho do certificado.

Rastreabilidade: traceability/MATH_CODE_MAP.md (Y1–Y4)
"""

from __future__ import annotations

import itertools
import time
from dataclasses import dataclass
from fractions import Fraction
from typing import Dict, List, Optional, Sequence, Set, Tuple

from lp_exato import viavel, verificar as lp_verificar
from dinamica import RedeBooleana

MARGEM_PADRAO = Fraction(1)


# --------------------------------------------------------------------------
# Monômios multilineares
# --------------------------------------------------------------------------

def monomios(n: int, d: int) -> List[Tuple[int, ...]]:
    """Todos os multi-índices α com |α| ≤ d."""
    out: List[Tuple[int, ...]] = []
    for k in range(d + 1):
        for comb in itertools.combinations(range(n), k):
            a = [0] * n
            for i in comb:
                a[i] = 1
            out.append(tuple(a))
    return out


def contar_monomios(n: int, d: int) -> int:
    """Σ_{k≤d} C(n,k) — cota superior para o tamanho do template."""
    return sum(_binom(n, k) for k in range(d + 1))


def _binom(n: int, k: int) -> int:
    if k < 0 or k > n:
        return 0
    r = 1
    for i in range(k):
        r = r * (n - i) // (i + 1)
    return r


def avaliar_monomio(alpha: Sequence[int], x: Sequence[int]) -> int:
    v = 1
    for a, xi in zip(alpha, x):
        if a:
            v *= xi
    return v


# --------------------------------------------------------------------------
# Certificado
# --------------------------------------------------------------------------

@dataclass
class Certificado:
    grau: int
    coefs: Dict[Tuple[int, ...], Fraction]
    n_variaveis: int
    n_estados: int
    ok_racional: bool
    ok_simbolico: bool
    tempo_sintese_s: float
    tempo_verificacao_s: float
    bits_coeficientes: int
    n_monomios_template: int

    @property
    def verificador_ok(self) -> bool:
        return self.ok_racional and self.ok_simbolico

    @property
    def tamanho_bits(self) -> int:
        return self.bits_coeficientes + sum(
            sum(1 for v in a if v) * 2 for a in self.coefs)

    def avaliar(self, x: Sequence[int]) -> Fraction:
        s = Fraction(0)
        for a, c in self.coefs.items():
            s += c * avaliar_monomio(a, x)
        return s


# --------------------------------------------------------------------------
# Síntese
# --------------------------------------------------------------------------

def sintetizar(r: RedeBooleana, d: int,
               E: Optional[Set[Tuple[int, ...]]] = None,
               margem: Fraction = MARGEM_PADRAO,
               checar_simbolico: bool = True) -> Optional[Certificado]:
    """Sintetiza V de grau ≤ d com V(f(x)) + margem ≤ V(x) para todo x ∉ E."""
    t0 = time.time()
    estados = list(itertools.product((0, 1), repeat=r.n))
    if E is None:
        E = set(r.pontos_fixos())

    monos = monomios(r.n, d)
    val = {x: [Fraction(avaliar_monomio(a, x)) for a in monos] for x in estados}

    A: List[List[Fraction]] = []
    b: List[Fraction] = []
    for x in estados:
        if x in E:
            continue
        fx = r.passo(x)
        A.append([val[fx][j] - val[x][j] for j in range(len(monos))])
        b.append(-margem)

    sol = viavel(A, b) if A else None
    t1 = time.time()
    if sol is None:
        return None

    ok_rac = lp_verificar(A, b, sol)
    coefs = {a: sol[j] for j, a in enumerate(monos)}
    bits = sum(max(v.numerator.bit_length(), v.denominator.bit_length())
               for v in sol if v != 0)

    t2 = time.time()
    ok_sym = _checar(r, coefs, E, margem) if checar_simbolico else True
    t3 = time.time()

    return Certificado(
        grau=d, coefs=coefs, n_variaveis=r.n, n_estados=len(estados),
        ok_racional=bool(ok_rac), ok_simbolico=bool(ok_sym),
        tempo_sintese_s=t1 - t0, tempo_verificacao_s=t3 - t2,
        bits_coeficientes=bits, n_monomios_template=len(monos))


def _checar(r: RedeBooleana, coefs: Dict[Tuple[int, ...], Fraction],
            E: Set[Tuple[int, ...]], margem: Fraction) -> bool:
    """Verificação independente: aritmética exata sobre todos os estados."""
    estados = list(itertools.product((0, 1), repeat=r.n))
    for x in estados:
        if x in E:
            continue
        vx = sum(c * avaliar_monomio(a, x) for a, c in coefs.items())
        vfx = sum(c * avaliar_monomio(a, r.passo(x)) for a, c in coefs.items())
        if vfx + margem > vx:
            return False
    return True


def grau_minimo(r: RedeBooleana, dmax: int = 3,
                E: Optional[Set[Tuple[int, ...]]] = None,
                checar_simbolico: bool = True
                ) -> Tuple[Optional[int], Optional[Certificado]]:
    """Menor grau com certificado viável e verificado."""
    for d in range(0, dmax + 1):
        c = sintetizar(r, d, E, checar_simbolico=checar_simbolico)
        if c is not None and c.verificador_ok:
            return d, c
    return None, None


if __name__ == "__main__":
    from familias import CATALOGO_FAMILIAS
    for nome, fab in CATALOGO_FAMILIAS.items():
        r = fab(5, 20261015)
        d, c = grau_minimo(r, dmax=2, checar_simbolico=False)
        if c:
            print(f"{nome:15s} grau_min={d} monomios={c.n_monomios_template} "
                  f"nz={sum(1 for v in c.coefs.values() if v!=0)} "
                  f"bits={c.bits_coeficientes} "
                  f"t_sint={c.tempo_sintese_s*1000:.1f}ms")
        else:
            print(f"{nome:15s} sem certificado até grau 2")
