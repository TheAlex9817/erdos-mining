import OAI.Analysis.Littlewood.Main

open OAI.AsymptoticallyMinimalLittlewood

-- Control 1 (positive): a planted sorry must report sorryAx.
theorem planted_sorry : (1 : ℕ) = 1 := by sorry
#print axioms planted_sorry

-- Control 2 (negative): the wrong bound shape (N instead of sqrt N) must be
-- rejected with a type mismatch.
example : ∀ η : ℝ, 0 < η → ∃ N₀ : ℕ, 1 ≤ N₀ ∧ ∀ N : ℕ, N₀ ≤ N →
    ∃ ε : Fin N → ℝ, IsRealSigning ε ∧
      ∀ z : ℂ, ‖z‖ = 1 → ‖littlewoodValue ε z‖ ≤ (1 + η) * (N : ℝ) := by
  exact main

-- Control 3 (negative): a weaker sign condition must be rejected with a type
-- mismatch.
example : ∀ η : ℝ, 0 < η → ∃ N₀ : ℕ, 1 ≤ N₀ ∧ ∀ N : ℕ, N₀ ≤ N →
    ∃ ε : Fin N → ℝ, (∀ k, |ε k| = 1) ∧
      ∀ z : ℂ, ‖z‖ = 1 → ‖littlewoodValue ε z‖ ≤ (1 + η) * Real.sqrt N := by
  exact main
