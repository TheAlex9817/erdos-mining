import Adapter.FC130

/-! Negative control for the FC 130 adapter: the negated chromatic-number
conclusion is not the Formal Conjectures proposition and must be rejected. -/

open scoped EuclideanGeometry
open EuclideanGeometry SimpleGraph

namespace FC130

theorem control_wrong :
    ∃ A : Set ℝ², A.Infinite ∧ InGeneralPosition A ∧
      (IntegerDistancePlaneGraph A).chromaticNumber ≠ ⊤ := by
  exact erdos_130

end FC130
