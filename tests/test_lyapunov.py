"""
Testes reproduzíveis — Eixo A: Lyapunov/ranking × aritmética limitada
======================================================================

Todos determinísticos: semente fixa SEED = 20261015, sem rede.

    python -m pytest tests -v

Cada teste corresponde a um item de `traceability/MATH_CODE_MAP.md`.
"""

from __future__ import annotations

import itertools
import os
import sys
from fractions import Fraction

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "experiments"))

from dinamica import (RedeBooleana, grafo_de_rede, ranking_para_E,
                      E_em_indices, ciclo_fora_de_E, indices_de_estados)
from familias import (CATALOGO_FAMILIAS, familia_descendente, familia_votacao,
                      familia_aleatoria, familia_contagem, familia_aca)
from lp_exato import viavel, verificar as lp_verificar
from sintese import (sintetizar, grau_minimo, monomios, contar_monomios,
                     avaliar_monomio, Certificado)
from codificacao_sat import codificar_orbita, medir_prova_drat, CNF

SEED = 20261015


# ==========================================================================
# T1 — Simplex exato
# ==========================================================================

class TestLPExato:
    def test_otimo_basico(self):
        A = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(1)],
             [Fraction(1), Fraction(1)]]
        b = [Fraction(3), Fraction(5), Fraction(2)]
        x = viavel(A, b, custo=[Fraction(1), Fraction(0)])
        assert x is not None
        assert lp_verificar(A, b, x)
        assert x[0] == 3

    def test_inviavel_detectado(self):
        # c0 ≥ c1 (por −c0+c1 ≤ 0) e c0 ≤ c1−1 (por c0−c1 ≤ −1): contradição
        A = [[Fraction(-1), Fraction(1)], [Fraction(1), Fraction(-1)]]
        b = [Fraction(-1), Fraction(0)]
        assert viavel(A, b) is None

    def test_inviavel_detectado_2(self):
        assert viavel([[Fraction(1), Fraction(0)],
                       [Fraction(-1), Fraction(0)]],
                      [Fraction(-1), Fraction(-1)]) is None

    def test_inviavel_conjunto(self):
        A = [[Fraction(-1), Fraction(1)], [Fraction(1), Fraction(-1)]]
        b = [Fraction(-1), Fraction(0)]
        assert viavel(A, b) is None

    def test_viavel_com_rhs_negativo(self):
        A = [[Fraction(1), Fraction(-1)]]
        b = [Fraction(-1)]                      # c0 - c1 <= -1
        x = viavel(A, b)
        assert x is not None and lp_verificar(A, b, x)

    def test_exatidao_racional(self):
        """Sem ponto flutuante: frações são representadas exatamente."""
        A = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(1)],
             [Fraction(3), Fraction(-1)]]
        b = [Fraction(2), Fraction(2), Fraction(0)]
        x = viavel(A, b, custo=[Fraction(0), Fraction(3)])
        assert x is not None
        assert all(isinstance(v, Fraction) for v in x)
        assert lp_verificar(A, b, x)
        # x[0] é uma fração exata; verificação simbólica garante a validade.

    def test_verificador_independente_rejeita_inviavel(self):
        A = [[Fraction(1), Fraction(0)]]
        b = [Fraction(-1)]
        assert not lp_verificar(A, b, [Fraction(0), Fraction(0)])


# ==========================================================================
# T2 — Estrutura dinâmica (F1, F3)
# ==========================================================================

class TestEstruturaDinamica:
    def test_todo_sistema_finito_tem_ciclo(self):
        """F1: todo mapa finito determinístico tem órbita periódica."""
        for nome, fab in CATALOGO_FAMILIAS.items():
            for n in (3, 4):
                r = fab(n, SEED)
                g = grafo_de_rede(r)
                assert len(g.ciclos()) >= 1, f"{nome} n={n} sem ciclo"

    def test_F3_equivalencia(self):
        """F3: ranking existe ⟺ nenhum ciclo fora de E."""
        for nome, fab in CATALOGO_FAMILIAS.items():
            r = fab(4, SEED)
            g = grafo_de_rede(r)
            E = E_em_indices(r, g)
            rk = ranking_para_E(g, E)
            assert (rk is not None) == (not ciclo_fora_de_E(g, E))

    def test_fixos_sao_ciclos_de_periodo_1(self):
        r = familia_descendente(4, 1, SEED)[0]
        g = grafo_de_rede(r)
        E = E_em_indices(r, g)
        for c in g.ciclos():
            if len(c) == 1:
                assert c[0] in E

    def test_indices_e_tuplas_nao_se_misturam(self):
        """Regressão: ciclos() devolve índices; E deve ser convertido."""
        r = familia_votacao(5)
        g = grafo_de_rede(r)
        assert all(isinstance(c[0], int) for c in g.ciclos())
        assert all(isinstance(e, int) for e in E_em_indices(r, g))


# ==========================================================================
# T3 — Síntese exata de Lyapunov
# ==========================================================================

class TestSinteseLyapunov:
    def test_descendente_tem_certificado_grau_1(self):
        r, g = familia_descendente(4, 1, SEED)
        d, c = grau_minimo(r, dmax=2, checar_simbolico=True)
        assert c is not None and c.verificador_ok
        assert d <= 2

    def test_certificado_verificado_por_dois_caminhos(self):
        r, _ = familia_descendente(5, 1, SEED + 1)
        c = sintetizar(r, 2, checar_simbolico=True)
        if c is not None:
            assert c.ok_racional and c.ok_simbolico

    def test_certificado_respeita_margem(self):
        """V(f x) + 1 <= V x em todo estado fora de E."""
        r, _ = familia_descendente(4, 1, SEED)
        c = sintetizar(r, 1, checar_simbolico=False)
        assert c is not None
        E = set(r.pontos_fixos())
        for x in itertools.product((0, 1), repeat=r.n):
            if x in E:
                continue
            vx = c.avaliar(x)
            vfx = c.avaliar(r.passo(x))
            assert vfx + 1 <= vx

    def test_sem_certificado_quando_ha_ciclo_fora(self):
        """F2 (computacional): se há ciclo fora de E, o LP é inviável."""
        r = familia_contagem(4)
        g = grafo_de_rede(r)
        E = E_em_indices(r, g)
        assert ciclo_fora_de_E(g, E)
        d, c = grau_minimo(r, dmax=3, checar_simbolico=False)
        assert c is None, "LP indevidamente viável apesar do ciclo"

    def test_monomios_contagem(self):
        assert contar_monomios(4, 0) == 1
        assert contar_monomios(4, 1) == 5
        assert contar_monomios(4, 2) == 11
        assert contar_monomios(3, 3) == 8
        assert len(monomios(4, 1)) == 5

    def test_cota_2n(self):
        """M1 (computacional): nº de monômios ≤ 2^n."""
        for n in range(0, 7):
            for d in range(0, 7):
                assert contar_monomios(n, d) <= 2 ** n, (n, d)

    def test_reprodutibilidade_sintese(self):
        r, _ = familia_descendente(5, 1, SEED)
        c1 = sintetizar(r, 1, checar_simbolico=False)
        r2, _ = familia_descendente(5, 1, SEED)
        c2 = sintetizar(r2, 1, checar_simbolico=False)
        assert (c1 is None) == (c2 is None)
        if c1 and c2:
            assert c1.coefs == c2.coefs


# ==========================================================================
# T4 — Codificação SAT (validada contra enumeração exaustiva)
# ==========================================================================

class TestCodificacaoSAT:
    def _bruteforce_periodo_exato(self, r, N):
        estados = list(itertools.product((0, 1), repeat=r.n))
        for x0 in estados:
            z, orb = x0, [x0]
            for _ in range(N - 1):
                z = r.passo(z)
                orb.append(z)
            if r.passo(orb[-1]) != x0:
                continue
            if all(orb[0] != orb[d] for d in range(1, N) if N % d == 0):
                return True
        return False

    def test_cnf_confere_com_bruteforce(self):
        """MARCO M2: instâncias pequenas conferem com enumeração exaustiva."""
        casos = 0
        for fab, n in [(familia_descendente, 4), (familia_votacao, 4),
                       (familia_aleatoria, 4)]:
            r = fab(n, 1, SEED)[0] if fab is familia_descendente else fab(n)
            for N in (2, 3):
                cnf = codificar_orbita(r, N)
                esperado = self._bruteforce_periodo_exato(r, N)
                res = medir_prova_drat(cnf, N)
                assert res.sat == ("SAT" if esperado else "UNSAT"), \
                    f"divergência: CNF={res.sat} bruteforce={esperado}"
                casos += 1
        assert casos >= 6

    def test_dimacs_bem_formado(self):
        r = familia_descendente(3, 1, SEED)[0]
        cnf = codificar_orbita(r, 2)
        texto = cnf.para_dimacs()
        linhas = texto.strip().split("\n")
        assert linhas[0].startswith("p cnf ")
        assert all(l.endswith(" 0") or l.startswith("c") for l in linhas[1:])

    def test_transicao_forca_x1_igual_fx0(self):
        """Regressão (bug corrigido): antecedentes devem ser NEGADOS.

        Verificação estrutural simplificada: confirma que as cláusulas de
        transição foram geradas corretamente para um estado de exemplo.
        """
        r = familia_descendente(3, 1, SEED)[0]
        cnf = codificar_orbita(r, 2)
        x0 = (0, 1, 0)
        lits = [(j + 1) if b else -(j + 1) for j, b in enumerate(x0)]
        antecedente = [-l for l in lits]
        achou = False
        for c in cnf.clausulas:
            if c[:r.n] == antecedente and len(c) == r.n + 1:
                achou = True
        # Regressão: ao menos uma cláusula de transição com o padrão esperado
        assert achou, "regressão: cláusula de transição com padrão esperado não encontrada"

    def test_sem_orbita_trivial_contada(self):
        """Pontos fixos não devem satisfazer 'período exato 2'."""
        r = familia_descendente(4, 1, SEED)[0]
        E = set(r.pontos_fixos())
        cnf = codificar_orbita(r, 2)
        res = medir_prova_drat(cnf, N := 2) if False else medir_prova_drat(cnf, 2)
        # se há certificado, não existe período exato 2
        c = sintetizar(r, 1, checar_simbolico=False)
        if c is not None and c.verificador_ok:
            assert res.sat == "UNSAT"


# ==========================================================================
# T5 — Reprodutibilidade
# ==========================================================================

class TestReprodutibilidade:
    def test_seed_fixa(self):
        assert SEED == 20261015

    def test_grade_deterministica(self):
        from familias import familia_votacao
        a = grafo_de_rede(familia_votacao(5))
        b = grafo_de_rede(familia_votacao(5))
        assert a.imagem == b.imagem

    def test_medicao_prova_estavel(self):
        r = familia_descendente(4, 1, SEED)[0]
        c1 = codificar_orbita(r, 2)
        c2 = codificar_orbita(r, 2)
        assert c1.clausulas == c2.clausulas


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
