import Target604

-- Control 1: the axiom printer detects a planted sorry.
theorem planted_sorry : (1:ℕ) = 2 := by sorry
#print axioms planted_sorry

-- Control 2: the wrong exponent shape (1+ε) must be rejected.
example (ε : ℝ) (hε : 0 < ε) : ∀ᶠ n : ℕ in atTop,
    (n : ℝ) ^ (1 + ε) ≤ (Erdos604Target.pinnedDistinctDistances n : ℝ) := by
  simpa only [← add_assoc] using Erdos604Target.erdos_604 ε hε
