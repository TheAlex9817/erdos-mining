import Lake
open Lake DSL

package replay184 where
  leanOptions := #[⟨`autoImplicit, false⟩]

require mathlib from git
  "https://github.com/leanprover-community/mathlib4" @ "d13f23b723b8a846827a245b89c10fc7d3f11612"

lean_lib OAI
lean_lib ComparatorChallenges
lean_lib Upstream where
  roots := #[`Upstream.Erdos184]
