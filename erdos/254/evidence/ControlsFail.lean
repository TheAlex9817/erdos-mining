import Adapter.FC254

/-! Negative control for the FC 254 adapter: the negated conclusion is not the
Formal Conjectures proposition and must be rejected. -/

open Filter Set

namespace FC254

theorem control_wrong :
    ∀ (A : Set ℕ),
      (Tendsto (fun x : ℕ ↦ (A ∩ Icc 1 (2 * x)).ncard - (A ∩ Icc 1 x).ncard) atTop atTop) ∧
      (∀ θ : ℝ, 0 < θ → θ < 1 → ¬ Summable (fun n : A ↦ distToNearestInt (θ * (n : ℝ)))) →
        ∀ᶠ m in atTop, ¬ IsSumOfDistinct A m := by
  exact erdos_254

end FC254
