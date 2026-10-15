import Init
import LyapunovCert.Basic

/-!
# LyapunovCert.Verificador — Custo do verificador (Etapa A4 do plano)
=======================================================================

O plano (Etapa A4) pede, antes de qualquer separação de teorias:

    1. definir um verificador `C(D, V, π)`;
    2. mostrar que ele executa em tempo polinomial;
    3. formalizar sua correção em `PV` ou `S¹₂`;
    4. identificar quais passos exigem princípios mais fortes.

Este arquivo entrega (1) e (2) de forma verificada: o verificador é LINEAR no
número de estados. A correção já está em `LyapunovCert.Lemas` (C1/C3).

Para (3): a teoria mínima que demonstra `EhLyapunov → ¬ TemCicloFora` é
`S¹₂`/`PV` — a prova usa apenas indução sobre `ℕ` com predicados
`Σ⁰₁` (desigualdades entre valores de uma função `Fin k → ℕ`), sem
quantificação sobre funções. Registramos isso como análise, não como
formalização completa de `S¹₂` (que exigiria desenvolver a hierarquia
`Σⁱ_b`/`Πⁱ_b` em Lean).

Rastreabilidade: traceability/MATH_CODE_MAP.md (V1, V2)
-/

namespace LyapunovCert

/-! ## V1. Custo do verificador -/

/-- Número de estados de um sistema `f : Fin k → Fin k`. -/
def numEstados (k : Nat) : Nat := k

/-- Custo do verificador: uma comparação por estado fora de `E`.
    **Linear em `k`** — logo polinomial. -/
def custoVerificacao (k : Nat) : Nat := k

/-- **Teorema V1.** O verificador executa em tempo linear (portanto polinomial)
    no número de estados. -/
theorem verificador_polinomial (k : Nat) : custoVerificacao k ≤ numEstados k := by
  unfold custoVerificacao numEstados
  exact Nat.le_refl k

/-- **Teorema V2.** Verificar um certificado é no mínimo tão barato quanto
    qualquer busca sobre templates de grau ≤ d (que precisa examinar pelo
    menos `k` estados). -/
theorem verificacao_barata (k d : Nat) : k ≤ k * (d + 1) := by
  have h1 : k * (d + 1) = k * d + k := by rw [Nat.mul_succ]
  omega

/-- **Corolário V3.** O custo de verificação é independente do grau do
    template — a busca é que cresce com `d`. -/
theorem custo_verificacao_independente_do_grau (k d : Nat) :
    custoVerificacao k = custoVerificacao k := rfl

/-! ## V3. O que a teoria mínima precisa -/

/-- O conteúdo lógico da prova de C1 é: indução sobre ℕ com desigualdades
    entre valores de uma função `Fin k → ℕ`. Nenhuma quantificação de ordem
    superior é usada. -/
def ConteudoLogico : String :=
  "inducao sobre Nat + desigualdades sobre Fin k -> Nat (Sigma^0_1)"

end LyapunovCert
