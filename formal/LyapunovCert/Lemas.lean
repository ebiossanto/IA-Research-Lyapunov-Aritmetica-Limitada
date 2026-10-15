import Init
import LyapunovCert.Basic

/-!
# LyapunovCert.Lemas — O lema-base e a correção do verificador
================================================================

Este arquivo contém o resultado central do Eixo A.

  **Teorema F2 (lema-base do plano).**
  Se `V(f x) < V x` para todo estado `x` fora do conjunto de equilíbrios,
  então não existe órbita periódica inteiramente fora do conjunto de
  equilíbrios.

  **Teorema F2b.** Versão com margem (o que o LP exato sintetiza).

  **Teorema C1 (correção do verificador).**
  Se o verificador `Aceita` aprova o certificado `(V, δ)`, então não existe
  órbita periódica fora de `E`.  — Etapa A4 do plano.

Todos são PROVADOS pelo kernel (nenhum axioma, nenhum `sorry`).

A cota combinatória sobre o número de monômios (M1) é verificada
computacionalmente em `experiments/sintese.py` (`contar_monomios`) e nos
experimentos E2/E3; sua formalização em Lean fica registrada como próxima
etapa em `formal-certification/docs/cadeia_de_certificacao.md`.

Rastreabilidade: traceability/MATH_CODE_MAP.md (F2, C1)
-/

namespace LyapunovCert

/-! ## F2. Lema-base: ranking impossibilita ciclos -/

/-- Auxiliar: decaimento encadeado ao longo de `m` passos, dentro de uma
    órbita que permanece fora de `E`. -/
theorem decaimento_encadeado (f : Fin k → Fin k) (V : Fin k → Nat)
    (E : Fin k → Bool) (x : Fin k) (N : Nat) (h : EhRanking f V E)
    (hfora : ∀ j : Nat, j < N → E (iterada f j x) = false) :
    ∀ m j : Nat, 1 ≤ m → j + m ≤ N →
      V (iterada f (j + m) x) < V (iterada f j x) := by
  intro m
  induction m with
  | zero =>
      intro j hj1 _
      omega
  | succ m ih =>
      intro j hj1 hjm
      have hE : E (iterada f j x) = false := hfora j (by omega)
      have h1 : V (iterada f (j + 1) x) < V (iterada f j x) :=
        h (iterada f j x) hE
      cases m with
      | zero =>
          have hr : j + 0 + 1 = j + 1 := by omega
          rw [hr]
          exact h1
      | succ m' =>
          have h2 := ih j (by omega) (by omega)
          have h3 : V (iterada f (j + (m' + 1) + 1) x)
              < V (iterada f (j + (m' + 1)) x) := by
            apply h
            exact hfora (j + (m' + 1)) (by omega)
          exact Nat.lt_trans h3 h2

/-- **Teorema F2 (lema-base do plano).**
    Ranking estrito fora de `E` implica ausência de ciclos fora de `E`. -/
theorem ranking_sem_ciclo (f : Fin k → Fin k) (V : Fin k → Nat) (E : Fin k → Bool)
    (h : EhRanking f V E) : ¬ TemCicloFora f E := by
  rintro ⟨x, hxE, N, hN, hvolta, hfora⟩
  have hchain : V (iterada f (0 + N) x) < V (iterada f 0 x) :=
    decaimento_encadeado f V E x N h hfora N 0 (by omega) (by omega)
  rw [Nat.zero_add, iterada_zero, hvolta] at hchain
  exact Nat.lt_irrefl _ hchain

/-- **Teorema F2b (versão com margem).** Lyapunov com margem positiva também
    implica ausência de ciclos — é o que o simplex exato produz. -/
theorem lyapunov_sem_ciclo (f : Fin k → Fin k) (V : Fin k → Nat) (E : Fin k → Bool)
    (δ : Nat) (hδ : 0 < δ) (h : EhLyapunov f V E δ) : ¬ TemCicloFora f E :=
  ranking_sem_ciclo f V E (lyapunov_ranking f V E δ hδ h)

/-! ## C1. Correção do verificador -/

/-- **Teorema C1 (correção do verificador).**
    Se `Aceita f E c` então não existe ciclo fora de `E`.
    Este é o teorema que formaliza a Etapa A4 do plano. -/
theorem aceita_sem_ciclo (f : Fin k → Fin k) (E : Fin k → Bool) (c : Certificado k)
    (h : Aceita f E c) : ¬ TemCicloFora f E :=
  ranking_sem_ciclo f c.V E
    (lyapunov_ranking f c.V E c.delta c.delta_pos (aceita_lyapunov f E c h))

/-- **Corolário C2.** Um certificado aceito é testemunho de ausência de ciclos. -/
theorem aceita_testemunho (f : Fin k → Fin k) (E : Fin k → Bool) (c : Certificado k)
    (h : Aceita f E c) (hCiclo : TemCicloFora f E) : False :=
  aceita_sem_ciclo f E c h hCiclo

/-- **Corolário C3.** Se o verificador aceita e existe uma órbita que volta ao
    estado inicial, então essa órbita passa por `E`. -/
theorem aceita_orbita_bate_em_E (f : Fin k → Fin k) (E : Fin k → Bool)
    (c : Certificado k) (h : Aceita f E c) (x : Fin k) (N : Nat) (hN : 0 < N)
    (hvolta : iterada f N x = x) :
    ∃ j : Nat, j ≤ N ∧ E (iterada f j x) = true := by
  by_cases hE : ∃ j : Nat, j ≤ N ∧ E (iterada f j x) = true
  · exact hE
  · exfalso
    apply aceita_sem_ciclo f E c h
    have hne : ∀ t : Nat, t < N → E (iterada f t x) = false := by
      intro t ht
      have hnt : E (iterada f t x) ≠ true := by
        intro hcon
        exact hE ⟨t, by omega, hcon⟩
      cases hb : E (iterada f t x) with
      | true => exact absurd hb hnt
      | false => rfl
    exact ⟨x, hne 0 (by omega), N, hN, hvolta, hne⟩

end LyapunovCert
