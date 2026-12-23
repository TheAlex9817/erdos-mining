import Target138

open OAI.QuantitativeVanDerWaerden Filter

-- Control 1: a planted sorry must report sorryAx.
theorem planted_sorry : (1 : ℕ) = 1 := by sorry
#print axioms planted_sorry

-- Control 2: the wrong coefficient (1 instead of 1/100000) must be rejected.
-- Expected: type mismatch error at the next declaration.
example : ∃ K : ℕ, ∀ k ≥ K, ∀ r ≥ 2,
    (k : ℝ) ^ ((1 : ℝ) * k * (Nat.log 2 r : ℝ)) < (W r k : ℝ) := by
  exact uniform_lower_bound

-- Control 3: the wrong limit shape for the Formal Conjectures target must be
-- rejected (here: W itself diverges, without the k-th root).
-- Expected: type mismatch error at the next declaration.
example : atTop.Tendsto (fun k => (Erdos138.W k : ℝ)) atTop :=
  Erdos138Target.erdos_138
