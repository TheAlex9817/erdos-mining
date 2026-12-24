# Independent verification: Erdős Problem #593

## What was verified
Independent replay of the Lean 4 formalization in ericlisg/erdos-593-1177-lean (commit 5dcb6e4) for Erdős Problem #593: characterization of obligatory finite triple systems (class B). Verified build, hygiene, axiom audit, and statement match against Formal Conjectures.

## Environment
- Lean toolchain: leanprover/lean4:v4.28.0; Mathlib v4.28.0
- Build: `LEAN_NUM_THREADS=1 nice -n 19 lake build` (8091 jobs, exit 0)
- Memory guard: MemAvailable >= 4000 MB before invocation

## Per-check table
| Check | Result |
|---|---|
| Source identity (git HEAD) | 5dcb6e4906df03f2e4294b21be73b55db7736f5a |
| git status | clean |
| Build from source | PASS (8091 jobs, exit 0) |
| Hygiene scan (sorry/admit/axiom/native_decide/unsafe/implemented_by/extern/opaque/partial) | No code-level hits (comments only) |
| Axiom audit (publication certificate + main theorems) | [propext, Classical.choice, Quot.sound] |
| Planted-sorry control | sorryAx (as expected) |
| Statement match vs Formal Conjectures 593.lean | Aligned (see evidence/statement_comparison.txt) |
| leanchecker --fresh | NOT attempted (resources) |

## Statement mapping
Repo proves `Erdos593.full_resolution_unconditional : FullResolution` whose `problem593` field states: ∀ F : FTS, (Obligatory F ↔ Bclass F) ∧ (Bclass F ↔ F.reduce.IntrinsicObligatory). This is the claimed resolution: obligatory iff class B iff intrinsic Levi-graph condition.

## Limits
- leanchecker not attempted (resource constraints).
- Mathlib prebuilt cache used (.lake already fetched); no `lake exe cache get` run.
- FC adapter not compiled (Lean version mismatch v4.28 vs v4.35); relied on verbatim comparison.
- No push, no submission to erdosproblemaday.com.

## Attribution
Proof by Eric Li (arXiv:2606.24882); formalization by ericlisg/erdos-593-1177-lean. This package records an independent replay/audit by TheAlex9817/erdos-mining.