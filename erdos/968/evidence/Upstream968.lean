import Verify.Density

/-!
# Formal Conjectures' Erdős 968 statement, copied verbatim under a private namespace

This mirrors `FormalConjectures/ErdosProblems/968.lean` at commit
90d18f666eb98adec4eee4d12f1d37e30b4eb204, with the statement left `sorry`-proved as
upstream statements are. It exists only to compare statements against the adapter.
-/

open Filter Real

namespace Upstream.Erdos968

/-- `u n` is the normalized `n`th prime, defined as `pₙ / (n+1)`. -/
noncomputable def u (n : ℕ) : ℝ :=
  (n.nth Nat.Prime : ℝ) / (n + 1)

/-- Does the set `{n | u n < u (n+1)}` have positive lower density? -/
theorem erdos_968 : 0 < {n : ℕ | u n < u (n + 1)}.lowerDensity := by
  sorry

end Upstream.Erdos968
