import Bridge184

/-!
Vendored copy of the upstream (Formal Conjectures) statement, used only as the
bridge target for the kernel statement-fidelity check. The definitions it uses
are the verbatim Formal Conjectures copies in `Bridge184`.
-/

namespace Upstream

open SimpleGraph
open Filter
open scoped Classical

/-- A graph $H$ is a cycle or an edge if it is connected and 2-regular, or if it has exactly one
edge. -/
def IsCycleOrEdge {U : Type*} [Fintype U] (H : SimpleGraph U) : Prop :=
  open scoped Classical in
  (H.Connected ∧ H.IsRegularOfDegree 2) ∨ H.edgeFinset.card = 1

/-- The exact Formal Conjectures proposition `erdos_184`. -/
theorem erdos_184 :
    ∃ f : ℕ → ℝ,
      (f =O[atTop] fun n : ℕ ↦ (n : ℝ)) ∧
      ∀ {V : Type*} [Fintype V] [DecidableEq V] (G : SimpleGraph V),
      ∃ (D : Finset G.Subgraph),
        (∀ H ∈ D, IsCycleOrEdge H.coe) ∧
        IsDecomposition G D ∧
        (D.card : ℝ) ≤ f (Fintype.card V) := by
  sorry

end Upstream
