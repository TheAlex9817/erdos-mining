# Independent verification: Erdős Problem #1177

## What was verified
Independent replay of the Lean 4 formalization in ericlisg/erdos-593-1177-lean (commit 5dcb6e4) for Erdős Problem #1177: three clauses (answers yes / no / yes). Shared proof/replay evidence with erdos/593.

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
| Hygiene scan | No code-level hits |
| Axiom audit | [propext, Classical.choice, Quot.sound] |
| Planted-sorry control | sorryAx |
| Statement match vs Formal Conjectures 1177.lean | Aligned (see evidence/statement_comparison.txt) |
| leanchecker --fresh | NOT attempted |

## Three clauses (answers yes / no / yes)
1. Yes — nonempty F_G(aleph1) contains a member on ≤ 2^(2^aleph0) vertices.
2. No — F_G(aleph1) and F_H(aleph1) can each be nonempty with no common member.
3. Yes — nonemptiness at one uncountable cardinal implies nonemptiness at every uncountable cardinal.

## Limits
- leanchecker not attempted.
- Mathlib prebuilt cache used.
- FC adapter not compiled; verbatim comparison only.
- No push, no submission.

## Attribution
Proof by Eric Li (arXiv:2606.24882); formalization by ericlisg/erdos-593-1177-lean. Independent replay/audit by TheAlex9817/erdos-mining.