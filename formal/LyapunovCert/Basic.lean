import Init

/-!
# LyapunovCert.Basic — Definições: sistemas finitos, ranking, certificados
===========================================================================

Modelo (Fase 0/Fase 1 do plano): sistemas finitos determinísticos.

    f : Fin k → Fin k,   E : Fin k → Bool   (conjunto de equilíbrios)

Definições centrais:

  D1 `iterada`        — fⁿ(x)
  D2 `EhRanking`      — V(f x) < V x para todo x ∉ E  (função de ranking)
  D3 `EhLyapunov`     — V(f x) + δ ≤ V x  (versão com margem: o que o LP sintetiza)
  D4 `TemCicloFora`   — existe órbita periódica inteiramente em X∖E
  D5 `Certificado`    — estrutura de dados do verificador
  D6 `Aceita`         — predicado do verificador (correção em `Correcao.lean`)

Rastreabilidade: traceability/MATH_CODE_MAP.md (D1–D6)
-/

namespace LyapunovCert

/-! ## D1. Iterada -/

/-- A n-ésima iterada de `f` aplicada a `x`. -/
def iterada (f : Fin k → Fin k) : Nat → Fin k → Fin k
  | 0, x => x
  | n + 1, x => f (iterada f n x)

@[simp] theorem iterada_zero (f : Fin k → Fin k) (x : Fin k) :
    iterada f 0 x = x := rfl

@[simp] theorem iterada_succ (f : Fin k → Fin k) (n : Nat) (x : Fin k) :
    iterada f (n + 1) x = f (iterada f n x) := rfl

theorem iterada_add (f : Fin k → Fin k) (m n : Nat) (x : Fin k) :
    iterada f (m + n) x = iterada f n (iterada f m x) := by
  induction n generalizing x with
  | zero => rfl
  | succ n ih =>
      have h : m + (n + 1) = (m + n) + 1 := by omega
      rw [h]
      show f (iterada f (m + n) x) = iterada f (n + 1) (iterada f m x)
      rw [ih]
      rfl

/-- Ponto fixo: `f x = x`. -/
def EhFixo (f : Fin k → Fin k) (x : Fin k) : Prop := f x = x

theorem iterada_fixo (f : Fin k → Fin k) (x : Fin k) (h : EhFixo f x) (n : Nat) :
    iterada f n x = x := by
  induction n with
  | zero => rfl
  | succ n ih =>
      show f (iterada f n x) = x
      rw [ih, h]

/-! ## D2. Ranking e Lyapunov -/

/-- **D2.** `V` é função de ranking fora de `E`: decresce estritamente a cada
    passo, para todo estado fora de `E`. -/
def EhRanking (f : Fin k → Fin k) (V : Fin k → Nat) (E : Fin k → Bool) : Prop :=
  ∀ x : Fin k, E x = false → V (f x) < V x

/-- **D3.** Versão com margem `δ ≥ 1`: `V(f x) + δ ≤ V x` — é exatamente o que
    o simplex exato sintetiza. -/
def EhLyapunov (f : Fin k → Fin k) (V : Fin k → Nat) (E : Fin k → Bool)
    (δ : Nat) : Prop :=
  ∀ x : Fin k, E x = false → V (f x) + δ ≤ V x

/-- Margem positiva implica ranking estrito. -/
theorem lyapunov_ranking (f : Fin k → Fin k) (V : Fin k → Nat) (E : Fin k → Bool)
    (δ : Nat) (hδ : 0 < δ) (h : EhLyapunov f V E δ) : EhRanking f V E :=
  fun x hx => by
    have := h x hx
    omega

/-! ## D4. Ciclos fora de E -/

/-- **D4.** Existe órbita periódica inteiramente contida em `X ∖ E`. -/
def TemCicloFora (f : Fin k → Fin k) (E : Fin k → Bool) : Prop :=
  ∃ x : Fin k,
    (E x = false) ∧ (∃ N : Nat, 0 < N ∧ iterada f N x = x
      ∧ (∀ j : Nat, j < N → E (iterada f j x) = false))

/-- Ciclo de período mínimo (exato) `N`: volta a `x` sem repetir antes,
    e todos os pontos do ciclo estão fora de `E`. -/
def TemCicloMinimo (f : Fin k → Fin k) (E : Fin k → Bool) (N : Nat) : Prop :=
  ∃ x : Fin k,
    (E x = false ∧ 0 < N ∧ iterada f N x = x)
    ∧ (∀ j : Nat, 0 < j → j < N → iterada f j x ≠ x)
    ∧ (∀ j : Nat, j < N → E (iterada f j x) = false)

/-- Ciclo de período exato implica ciclo fora de E. -/
theorem ciclo_minimo_ciclo_fora (f : Fin k → Fin k) (E : Fin k → Bool) (N : Nat)
    (h : TemCicloMinimo f E N) : TemCicloFora f E := by
  obtain ⟨x, hv, hmin, hfora⟩ := h
  obtain ⟨hxE, hN, hvolta⟩ := hv
  refine ⟨x, hxE, N, hN, hvolta, ?_⟩
  intro j hj
  exact hfora j hj

/-! ## D5. Certificado (estrutura do verificador) -/

/-- **D5.** Certificado de Lyapunov: uma função `V` e uma margem `δ`.
    Representação finita e verificável — o objeto que o LP exato produz. -/
structure Certificado (k : Nat) where
  V : Fin k → Nat
  delta : Nat
  delta_pos : 0 < delta

/-- **D6.** Predicado do verificador: aceita o certificado se a condição de
    Lyapunov vale em todos os estados fora de E. -/
def Aceita (f : Fin k → Fin k) (E : Fin k → Bool) (c : Certificado k) : Prop :=
  ∀ x : Fin k, E x = false → c.V (f x) + c.delta ≤ c.V x

/-- Se o verificador aceita, o certificado é de fato um Lyapunov. -/
theorem aceita_lyapunov (f : Fin k → Fin k) (E : Fin k → Bool) (c : Certificado k)
    (h : Aceita f E c) : EhLyapunov f c.V E c.delta := h

end LyapunovCert
