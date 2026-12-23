import Mathlib

/-!
Vendored copy of the upstream (Formal Conjectures) statement, used only as the
bridge target for the kernel statement-fidelity check. Copied verbatim from
`FormalConjectures/ErdosProblems/1150.lean` (google-deepmind/formal-conjectures,
commit 064100a8918e62900d24066f9c66a6976d8366bb, Apache-2.0).
-/

open scoped Polynomial

namespace Upstream

/-- The exact Formal Conjectures proposition `erdos_1150`. -/
theorem erdos_1150 :
    ¬ ∃ c > 0, ∀ᶠ n in Filter.atTop,
      ∀ P : ℂ[X],  (∀ i ≤ P.natDegree, P.coeff i = - 1 ∨ P.coeff i = 1) → P.natDegree = n →
        ⨆ z : Metric.sphere (0 : ℂ) 1, ‖P.eval (z : ℂ)‖ > (1 + c) * Real.sqrt n := by
  sorry
