import Bridge138

/-!
Vendored copy of the upstream (Formal Conjectures) statement, used only as the
bridge target for the kernel statement-fidelity check. The definitions it uses
are the verbatim Formal Conjectures copies in `Bridge138`.
-/

namespace Upstream

open Filter

/-- The exact Formal Conjectures proposition `erdos_138`
(`FormalConjectures/ErdosProblems/138.lean`):
`atTop.Tendsto (fun k => (W k : ℝ)^(1/(k : ℝ))) atTop`. -/
theorem erdos_138 : atTop.Tendsto (fun k => (Erdos138.W k : ℝ) ^ (1 / (k : ℝ))) atTop := by
  sorry

end Upstream
