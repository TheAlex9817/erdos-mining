/-
An independent adapter from the kernel-checked OpenAI theorem
`OAI.GaussianMoat.fullMain` (MainEndpoint) to the exact statement of Erdős 952
as carried by Formal Conjectures (FormalConjectures/ErdosProblems/952.lean).

The statement below is copied verbatim from the Formal Conjectures file
(Google DeepMind, Apache-2.0), including its `Prime` (monoid prime element of
`GaussianInt`), its `norm` (the ℤ-valued norm of a Gaussian integer) and its
`ℤ`-valued step bound `C`. The only addition is the proof.
-/
import OAI.NumberTheory.GaussianMoat.Main

namespace Erdos952

open OAI

/-- Formal Conjectures' `erdos_952`, derived from OpenAI's kernel-checked
`OAI.GaussianMoat.fullMain`. -/
theorem erdos_952 :
  ¬ ∃ (x : ℕ → GaussianInt) (C : ℤ),
    Function.Injective x ∧
      ∀ n, Prime (x n) ∧ (x (n + 1) - x n).norm < C := by
  rintro ⟨x, C, hx, h⟩
  -- The step bound is a strict upper bound by an integer, so C is positive.
  have hC : 0 < C := lt_of_le_of_lt (GaussianInt.norm_nonneg _) (h 0).2
  -- Distance in ℂ is the square root of the Gaussian-integer norm.
  have hdist : ∀ n, dist ((x (n + 1) : ℂ)) ((x n) : ℂ) =
      Real.sqrt (((x (n + 1) - x n).norm : ℤ) : ℝ) := by
    intro n
    rw [dist_eq_norm, ← GaussianInt.toComplex_sub, Complex.norm_def,
      ← GaussianInt.intCast_real_norm]
  -- OpenAI's theorem: no injective sequence of irreducible Gaussian integers
  -- has all steps of length at most any fixed real D.
  refine OAI.GaussianMoat.fullMain.1 (Real.sqrt (C : ℝ)) x
    (fun n => Prime.irreducible (h n).1) hx (fun n => ?_)
  rw [hdist n]
  exact Real.sqrt_le_sqrt (by exact_mod_cast (h n).2.le)

end Erdos952
