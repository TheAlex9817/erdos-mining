import Target952

-- Control 2 (expected to FAIL): the reversed bound. MainEndpoint bounds the
-- step length from above; a lower bound on the step length is a different
-- shape and must not be derivable from it. The final `exact_mod_cast` needs
-- `norm ≤ C` but only `C ≤ norm` is available, so elaboration must fail.
example : ¬ ∃ (x : ℕ → GaussianInt) (C : ℤ),
    Function.Injective x ∧ ∀ n, Prime (x n) ∧ C < (x (n + 1) - x n).norm := by
  rintro ⟨x, C, hx, h⟩
  refine OAI.GaussianMoat.fullMain.1 (Real.sqrt (C : ℝ)) x
    (fun n => Prime.irreducible (h n).1) hx (fun n => ?_)
  have hdist : dist ((x (n + 1) : ℂ)) ((x n) : ℂ) =
      Real.sqrt (((x (n + 1) - x n).norm : ℤ) : ℝ) := by
    rw [dist_eq_norm, ← GaussianInt.toComplex_sub, Complex.norm_def,
      ← GaussianInt.intCast_real_norm]
  rw [hdist]
  exact Real.sqrt_le_sqrt (by exact_mod_cast (h n).2.le)
