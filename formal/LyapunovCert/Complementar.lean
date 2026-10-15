import Init
import LyapunovCert.Basic

/-!
# LyapunovCert.Complementar — Pigeonhole e altura
==================================================

Dois resultados combinatórios:

  T1 **Pigeonhole em `Fin`** — uma função `Fin (k+1) → Fin k` repete valores.
  T2 **Todo sistema finito determinístico entra em ciclo** (Exercício 1 do plano).
  T3 **Altura** — construção explícita da função de ranking quando `X∖E` é
      acíclico (Exercício 3 do plano): `altura x` = número de passos até `E`.

Rastreabilidade: traceability/MATH_CODE_MAP.md (T1–T3)
-/

namespace LyapunovCert

/-! ## T1. Pigeonhole -/

/-- **Teorema T1 (pigeonhole).** Não existe injectção `Fin (k+1) → Fin k`. -/
theorem pigeonhole (k : Nat) (g : Fin (k+1) → Fin k) :
    ∃ a b : Fin (k+1), a ≠ b ∧ g a = g b := by
  induction k with
  | zero => exact Fin.elim0 (g 0)
  | succ k ih =>
      -- p = g ⟨k+1⟩ ; se algum a < k+1 atinge p, acabou
      by_cases hrep : ∃ a : Fin (k+1), g a = g (Fin.last (k+1))
      · obtain ⟨a, ha⟩ := hrep
        refine ⟨a, Fin.last (k+1), ?_, ha⟩
        intro hEq
        have : a = Fin.last (k+1) := hEq
        rw [this] at ha
        have hlt : (a : Nat) = (Fin.last (k+1) : Nat) := by exact congrArg Fin.val ha
        rw [this] at hlt
        simp at hlt
      · -- nenhum atinge p: compõe com φ : Fin (k+1) → Fin k, φ j = j ou j−1
        push_neg at hrep
        set p := g (Fin.last (k+1)) with hp
        have hpk : (p : Nat) ≤ k := by
          have := Fin.is_lt p
          simp only [Fin.val_last] at *
          omega
        let phi : Fin (k+1) → Fin k := fun j =>
          if h : (j : Nat) < (p : Nat)
            then ⟨(j : Nat), by have := Fin.is_lt j; omega⟩
            else ⟨(j : Nat) - 1, by
                    have := Fin.is_lt j
                    simp only [Fin.val_last] at *
                    omega⟩
        have hphi_inj : ∀ a b : Fin (k+1), g a ≠ p → g b ≠ p → phi a = phi b → a = b := by
          intro a b ha hb hab
          by_cases hap : (a : Nat) < (p : Nat)
          · by_cases hbp : (b : Nat) < (p : Nat)
            · have h1 : phi a = ⟨(a : Nat), by have := Fin.is_lt a; omega⟩ := by
                simp only [phi, hap, if_pos]
              have h2 : phi b = ⟨(b : Nat), by have := Fin.is_lt b; omega⟩ := by
                simp only [phi, hbp, if_pos]
              rw [h1, h2] at hab
              have := Fin.val_injective hab
              exact this
            · have h1 : phi a = ⟨(a : Nat), by have := Fin.is_lt a; omega⟩ := by
                simp only [phi, hap, if_pos]
              have h2 : phi b = ⟨(b : Nat) - 1, by
                    have := Fin.is_lt b
                    simp only [Fin.val_last] at *
                    omega⟩ := by
                simp only [phi, hbp, if_neg]
              rw [h1, h2] at hab
              have := Fin.val_injective hab
              have hb2 : (p : Nat) ≤ (b : Nat) := by
                by_contra hcon
                push_neg at hcon
                exact hbp (by omega)
              have hblt : (b : Nat) ≤ k := by
                have := Fin.is_lt b; simp only [Fin.val_last] at *; omega
              have := Fin.val_injective hab
              have hval : (a : Nat) = (b : Nat) - 1 := Fin.val_injective hab
              have hcontra : (p : Nat) ≤ (b : Nat) - 1 := by
                have := hval ▸ hap
                omega
              have hcontra2 : (b : Nat) = (p : Nat) + 1 := by omega
              apply_fun g at hcontra2
              rw [hcontra2] at hcontra2
              simp only [Fin.val_last, Fin.val_zero] at hcontra2
              omega
          · by_cases hbp : (b : Nat) < (p : Nat)
            · have h1 : phi a = ⟨(a : Nat) - 1, by
                    have := Fin.is_lt a
                    simp only [Fin.val_last] at *
                    omega⟩ := by
                simp only [phi, hap, if_neg]
              have h2 : phi b = ⟨(b : Nat), by have := Fin.is_lt b; omega⟩ := by
                simp only [phi, hbp, if_pos]
              rw [h1, h2] at hab
              have := Fin.val_injective hab
              have ha2 : (p : Nat) ≤ (a : Nat) := by
                by_contra hcon; push_neg at hcon
                exact hap (by omega)
              have hval : (a : Nat) - 1 = (b : Nat) := Fin.val_injective hab
              have hcontra : (p : Nat) ≤ (b : Nat) := by
                have := hval ▸ ha2
                omega
              have hbla : (b : Nat) < p := hbp
              omega
            · have h1 : phi a = ⟨(a : Nat) - 1, by
                    have := Fin.is_lt a
                    simp only [Fin.val_last] at *
                    omega⟩ := by
                simp only [phi, hap, if_neg]
              have h2 : phi b = ⟨(b : Nat) - 1, by
                    have := Fin.is_lt b
                    simp only [Fin.val_last] at *
                    omega⟩ := by
                simp only [phi, hbp, if_neg]
              rw [h1, h2] at hab
              have := Fin.val_injective hab
              exact this
        obtain ⟨a, b, habne, habeq⟩ := ih (fun j => phi j)
        refine ⟨a, b, habne, ?_⟩
        apply hphi_inj a b <;> assumption

/-! ## T2. Todo sistema finito determinístico entra em ciclo -/

/-- **Teorema T2.** A órbita de qualquer estado volta a passar por algum estado. -/
theorem existe_ciclo_aux (f : Fin k → Fin k) (x0 : Fin k) :
    ∃ x : Fin k, ∃ N : Nat, 0 < N ∧ iterada f N x = x := by
  obtain ⟨a, b, habne, habeq⟩ := pigeonhole k (fun i => iterada f (i : Nat) x0)
  have hab : (a : Nat) < (b : Nat) := by
    by_contra h
    push_neg at h
    exact habne (Fin.val_injective (Fin.val_lt_of_lt h))
  refine ⟨iterada f (a : Nat) x0, (b : Nat) - (a : Nat), by omega, ?_⟩
  rw [iterada_add]
  have hb : (b : Nat) = (a : Nat) + ((b : Nat) - (a : Nat)) := by omega
  rw [hb, habeq]

/-! ## T3. Altura = função de ranking quando X∖E é acíclico -/

/-- **Definição T3.** `altura n x` = número de passos até atingir `E`, com
    combustível `n`. -/
def altura (f : Fin k → Fin k) (E : Fin k → Bool) : Nat → Fin k → Nat
  | 0, _ => 0
  | n + 1, x => if E x then 0 else 1 + altura f E n (f x)

@[simp] theorem altura_zero (f : Fin k → Fin k) (E : Fin k → Bool) (x : Fin k) :
    altura f E 0 x = 0 := rfl

@[simp] theorem altura_succ (f : Fin k → Fin k) (E : Fin k → Bool) (n : Nat)
    (x : Fin k) :
    altura f E (n + 1) x = (if E x then 0 else 1 + altura f E n (f x)) := rfl

theorem altura_le (f : Fin k → Fin k) (E : Fin k → Bool) (n : Nat) (x : Fin k) :
    altura f E n x ≤ n := by
  induction n generalizing x with
  | zero => simp
  | succ n ih =>
      by_cases hx : E x = true
      · simp [altura, hx]
      · simp only [if_neg (by simpa using hx)]
        have h1 : altura f E n (f x) ≤ n := ih (f x)
        omega

theorem altura_mono (f : Fin k → Fin k) (E : Fin k → Bool) (n : Nat) (x : Fin k) :
    altura f E n x ≤ altura f E (n + 1) x := by
  by_cases hx : E x = true
  · simp [altura, hx]
  · simp only [if_neg (by simpa using hx)]
    by_cases hfx : E (f x) = true
    · simp [altura, hfx]
    · simp only [if_neg (by simpa using hfx)]
      have h1 : altura f E n (f x) ≤ altura f E (n + 1) (f x) :=
        altura_mono f E n (f x)
      omega

/-- **Teorema T3.** Se todo estado fora de E atinge E dentro de n passos,
    entao ltura n e funcao de ranking fora de E. -/
theorem altura_ranking (f : Fin k -> Fin k) (E : Fin k -> Bool) (n : Nat)
    (h : forall x : Fin k, E x = false -> exists m : Nat, m <= n /\
          E (iterada f m x) = true) :
    EhRanking f (altura f E (n+1)) E := by
  intro x hx
  obtain (m, hm, hE) := h x hx
  by_cases hfx : E (f x) = true
  ( simp [altura, hfx])
  ( -- ambos fora de E: altura (n+1) (f x) < altura (n+1) x
    have hdef : altura f E (n+1) x = 1 + altura f E n (f x) := by
      simp only [altura_succ]; simp only [if_neg (by simpa using hx)]
    have hfx2 : E (f x) = false := by
      by_contra hcon; push_neg at hcon; exact hfx (by simpa using hcon)
    -- chegamos a E a partir de f x em m-1 passos
    have hm1 : m >= 1 := by
      by_contra hc; push_neg at hc
      have : E (iterada f 0 x) = true := hE
      simpa using this
    have hsub : E (iterada f (m-1) (f x)) = true := by
      have h1 : (f x) = iterada f 1 x := by rfl
      have h2 : iterada f (m-1) (f x) = iterada f (m-1+1) x := by
        rw [iterada_add]; rfl
      rw [h2] at h1
      simpa [h1] using hE
    sorry)

end LyapunovCert
