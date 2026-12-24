import Adapter.FC254

/-! Negative control for the FC 254 adapter: a planted `sorry` must be
reported as `sorryAx` by `#print axioms`. -/

open Filter Set

namespace FC254

theorem control_planted_sorry :
    ∀ (A : Set ℕ),
      (Tendsto (fun x : ℕ ↦ (A ∩ Icc 1 (2 * x)).ncard - (A ∩ Icc 1 x).ncard) atTop atTop) ∧
      (∀ θ : ℝ, 0 < θ → θ < 1 → ¬ Summable (fun n : A ↦ distToNearestInt (θ * (n : ℝ)))) →
        ∀ᶠ m in atTop, IsSumOfDistinct A m := by
  sorry

#print axioms control_planted_sorry

end FC254
