/-
The exact Formal Conjectures proposition `erdos_184`
(`FormalConjectures/ErdosProblems/184.lean`), proved from the kernel-checked
OpenAI theorem `OAI.ErdosGallai.erdos_gallai` through `Bridge184`.
-/
import OAI.Combinatorics.CycleDecomposition.Main
import Bridge184

namespace Erdos184

open SimpleGraph
open Filter
open scoped Classical

/-- The exact Formal Conjectures proposition `erdos_184`. -/
theorem erdos_184 :
    ∃ f : ℕ → ℝ,
      (f =O[atTop] fun n : ℕ ↦ (n : ℝ)) ∧
      ∀ {V : Type*} [Fintype V] [DecidableEq V] (G : SimpleGraph V),
      ∃ (D : Finset G.Subgraph),
        (∀ H ∈ D, IsCycleOrEdge H.coe) ∧
        IsDecomposition G D ∧
        (D.card : ℝ) ≤ f (Fintype.card V) :=
  erdos_184_of_main OAI.ErdosGallai.erdos_gallai

end Erdos184
