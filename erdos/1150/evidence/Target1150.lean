import OAI.Analysis.Littlewood.Main

open scoped Polynomial

/-!
The exact Formal Conjectures proposition `erdos_1150`
(`FormalConjectures/ErdosProblems/1150.lean`, google-deepmind/formal-conjectures,
commit 064100a8918e62900d24066f9c66a6976d8366bb, Apache-2.0), proved from the
kernel-checked OpenAI theorem `OAI.AsymptoticallyMinimalLittlewood.main`.
-/

namespace Erdos1150Target

open OAI.AsymptoticallyMinimalLittlewood

theorem erdos_1150 :
    ¬ ∃ c > 0, ∀ᶠ n in Filter.atTop,
      ∀ P : ℂ[X],  (∀ i ≤ P.natDegree, P.coeff i = - 1 ∨ P.coeff i = 1) → P.natDegree = n →
        ⨆ z : Metric.sphere (0 : ℂ) 1, ‖P.eval (z : ℂ)‖ > (1 + c) * Real.sqrt n := by
  rintro ⟨c, hc, hlarge⟩
  have hc2 : (0:ℝ) < c/2 := by linarith
  obtain ⟨N₀, hN₀, hmain⟩ := main (c/2) hc2
  -- For every large n the sampler gives a signing whose polynomial of degree n
  -- has modulus at most (1+c) sqrt n on the unit circle.
  have key : ∀ n : ℕ, N₀ ≤ n + 1 →
      ((1+c/2)^2 / ((1+c)^2 - (1+c/2)^2) ≤ (n:ℝ)) →
      ∃ P : ℂ[X], (∀ i ≤ P.natDegree, P.coeff i = -1 ∨ P.coeff i = 1) ∧
        P.natDegree = n ∧
        ∀ z : ℂ, ‖z‖ = 1 → ‖P.eval z‖ ≤ (1 + c) * Real.sqrt n := by
    intro n hn hlarge_n
    obtain ⟨ε, hε, hεb⟩ := hmain (n+1) hn
    -- P = sum_k eps_k X^k
    let P : ℂ[X] := ∑ k : Fin (n+1), Polynomial.C ((ε k : ℂ)) * Polynomial.X ^ (k : ℕ)
    have hcoeff : ∀ m : ℕ, P.coeff m =
        if h : m < n+1 then (ε ⟨m, h⟩ : ℂ) else 0 := by
      intro m
      dsimp only [P]
      rw [Polynomial.finsetSum_coeff]
      by_cases hm : m < n+1
      · rw [dif_pos hm]
        have hterm : ∀ k : Fin (n+1),
            (Polynomial.C ((ε k : ℂ)) * Polynomial.X ^ (k : ℕ)).coeff m
              = if k = ⟨m, hm⟩ then (ε k : ℂ) else 0 := by
          intro k
          rw [Polynomial.coeff_C_mul, Polynomial.coeff_X_pow]
          by_cases hk : k = ⟨m, hm⟩
          · subst hk; simp
          · have hne : ¬ (m = (k:ℕ)) := fun h => hk (Fin.ext h.symm)
            rw [if_neg hne]
            simp [hk]
        rw [Finset.sum_congr rfl (fun k _ => hterm k)]
        rw [Finset.sum_ite_eq']
        simp
      · rw [dif_neg hm, Finset.sum_eq_zero]
        intro k _
        rw [Polynomial.coeff_C_mul, Polynomial.coeff_X_pow]
        have : ¬ m = (k:ℕ) := by have := k.isLt; omega
        rw [if_neg this, mul_zero]
    have hnat_le : P.natDegree ≤ n := by
      rw [Polynomial.natDegree_le_iff_coeff_eq_zero]
      intro m hm
      rw [hcoeff m, dif_neg (by omega)]
    have hcoeff_n : P.coeff n ≠ 0 := by
      rw [hcoeff n, dif_pos (Nat.lt_succ_self n)]
      have := hε ⟨n, Nat.lt_succ_self n⟩
      rcases this with h | h <;> simp [h]
    have hnat : P.natDegree = n :=
      Polynomial.natDegree_eq_of_le_of_coeff_ne_zero hnat_le hcoeff_n
    have heval : ∀ z : ℂ, P.eval z = littlewoodValue ε z := by
      intro z
      dsimp only [P]
      rw [littlewoodValue, Polynomial.eval_finsetSum]
      apply Finset.sum_congr rfl
      intro k _
      simp [Polynomial.eval_C, Polynomial.eval_mul, Polynomial.eval_pow]
    have hcoeff_sign : ∀ i ≤ P.natDegree, P.coeff i = -1 ∨ P.coeff i = 1 := by
      intro i hi
      rw [hcoeff i, dif_pos (hnat ▸ Nat.lt_succ_of_le hi)]
      have h := hε ⟨i, hnat ▸ Nat.lt_succ_of_le hi⟩
      rcases h with h | h <;> simp [h]
    refine ⟨P, hcoeff_sign, hnat, ?_⟩
    intro z hz
    rw [heval z]
    have h1 : ‖littlewoodValue ε z‖ ≤ (1+c/2) * Real.sqrt ((n:ℝ)+1) := by
      have := hεb z hz
      simpa [Nat.cast_add, Nat.cast_one] using this
    have h2 : (1+c/2) * Real.sqrt ((n:ℝ)+1) ≤ (1+c) * Real.sqrt n := by
      have hK : (0:ℝ) < (1+c)^2 - (1+c/2)^2 := by nlinarith
      have hn' : (1+c/2)^2 ≤ (n:ℝ) * ((1+c)^2 - (1+c/2)^2) := by
        have h := hlarge_n
        rw [div_le_iff₀ hK] at h
        linarith
      have hsq : (1+c/2)^2 * ((n:ℝ)+1) ≤ (1+c)^2 * (n:ℝ) := by nlinarith
      have h1' : (0:ℝ) ≤ 1+c/2 := by linarith
      have h2' : (0:ℝ) ≤ 1+c := by linarith
      calc (1+c/2) * Real.sqrt ((n:ℝ)+1)
          = Real.sqrt ((1+c/2)^2 * ((n:ℝ)+1)) := by
            rw [Real.sqrt_mul (by positivity), Real.sqrt_sq h1']
        _ ≤ Real.sqrt ((1+c)^2 * (n:ℝ)) := Real.sqrt_le_sqrt hsq
        _ = (1+c) * Real.sqrt (n:ℝ) := by
            rw [Real.sqrt_mul (by positivity), Real.sqrt_sq h2']
    linarith
  -- choose n large enough for all the eventual conditions
  have hlarge_n : ∀ᶠ n : ℕ in Filter.atTop,
      ((1+c/2)^2 / ((1+c)^2 - (1+c/2)^2) ≤ (n:ℝ)) := by
    obtain ⟨n0, hn0⟩ := exists_nat_ge ((1+c/2)^2 / ((1+c)^2 - (1+c/2)^2))
    exact Filter.eventually_atTop.mpr ⟨n0, fun n hn => le_trans hn0 (by exact_mod_cast hn)⟩
  have hn0 : ∀ᶠ n : ℕ in Filter.atTop, N₀ ≤ n + 1 :=
    Filter.eventually_atTop.mpr ⟨N₀, fun n hn => by omega⟩
  obtain ⟨n, hP, hn_large, hn₀⟩ := (hlarge.and (hlarge_n.and hn0)).exists
  obtain ⟨P, hsign, hdeg, hbound⟩ := key n hn₀ hn_large
  have hP' := hP P hsign hdeg
  have hsup : (⨆ z : Metric.sphere (0 : ℂ) 1, ‖P.eval (z : ℂ)‖) ≤ (1+c) * Real.sqrt n := by
    have : Nonempty (Metric.sphere (0 : ℂ) 1) := ⟨⟨1, by simp [Metric.mem_sphere]⟩⟩
    apply ciSup_le
    intro z
    exact hbound z (by simpa [dist_zero_right] using z.2)
  linarith

end Erdos1150Target
