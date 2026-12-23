/-
Negative controls: these must NOT compile. Each theorem states a wrong shape
that the kernel-checked theorem cannot prove; the elaborator must reject each
one, so this file is expected to produce errors.
-/
import Target184

namespace Erdos184Controls

open SimpleGraph
open Filter
open scoped Classical

open Erdos184

/-- WRONG (constant bound `k ≤ C` instead of `k ≤ C * n`): must be rejected. -/
theorem wrong_constant_bound :
    ∃ C : ℝ, 0 < C ∧ ∀ (n : ℕ) (G : SimpleGraph (Fin n)),
      ∃ k : ℕ, OAI.ErdosGallai.EdgeDecomposition G k ∧ (k : ℝ) ≤ C := by
  obtain ⟨C, hC, hmain⟩ := OAI.ErdosGallai.erdos_gallai
  exact ⟨C, hC, fun n G => (hmain n G).imp fun k hk => ⟨hk.1, hk.2⟩⟩

/-- WRONG (the bound evaluated at `0` instead of at the vertex count): must be rejected. -/
theorem wrong_f_zero :
    ∃ f : ℕ → ℝ,
      (f =O[atTop] fun n : ℕ ↦ (n : ℝ)) ∧
      ∀ {V : Type*} [Fintype V] [DecidableEq V] (G : SimpleGraph V),
      ∃ (D : Finset G.Subgraph),
        (∀ H ∈ D, IsCycleOrEdge H.coe) ∧
        IsDecomposition G D ∧
        (D.card : ℝ) ≤ f 0 := by
  obtain ⟨f, hf, h⟩ := Erdos184.erdos_184
  refine ⟨f, hf, fun V _ _ G => ?_⟩
  obtain ⟨D, hD, hdec, hcard⟩ := h G
  exact ⟨D, hD, hdec, hcard.trans (le_refl _)⟩

end Erdos184Controls
