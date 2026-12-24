import Adapter.FC130

/-! Negative control for the FC 130 adapter: a planted `sorry` must be
reported as `sorryAx` by `#print axioms`. -/

open scoped EuclideanGeometry
open EuclideanGeometry SimpleGraph

namespace FC130

theorem control_planted_sorry :
    ∃ A : Set ℝ², A.Infinite ∧ InGeneralPosition A ∧
      (IntegerDistancePlaneGraph A).chromaticNumber = ⊤ := by
  sorry

#print axioms control_planted_sorry

end FC130
