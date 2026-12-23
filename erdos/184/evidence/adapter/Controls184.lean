/-
Positive control: a planted `sorry` in the exact target statement must be
reported as `sorryAx` by `#print axioms`. This file compiles on purpose.
-/
import OAI.Combinatorics.CycleDecomposition.Main
import Bridge184

namespace Erdos184Controls

open SimpleGraph
open Filter
open scoped Classical

open Erdos184

/-- The exact Formal Conjectures proposition, with a planted `sorry`. -/
theorem erdos_184_planted :
    ∃ f : ℕ → ℝ,
      (f =O[atTop] fun n : ℕ ↦ (n : ℝ)) ∧
      ∀ {V : Type*} [Fintype V] [DecidableEq V] (G : SimpleGraph V),
      ∃ (D : Finset G.Subgraph),
        (∀ H ∈ D, IsCycleOrEdge H.coe) ∧
        IsDecomposition G D ∧
        (D.card : ℝ) ≤ f (Fintype.card V) := by
  sorry

#print axioms erdos_184_planted

end Erdos184Controls
