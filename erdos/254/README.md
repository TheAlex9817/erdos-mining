# Erdős #254: independent verification of the starfleet Lean solution

**Status: verified replay/audit (with limits below).**

## The problem

[erdosproblems.com/254](https://www.erdosproblems.com/254), verbatim:

> Let $A\subseteq \mathbb{N}$ be such that $\lvert A\cap [1,2x]\rvert -\lvert A\cap [1,x]\rvert \to \infty$ as $x\to \infty$ and $\sum_{n\in A} \{ \theta n\}=\infty$ for every $\theta\in (0,1)$, where $\{x\}$ is the distance of $x$ from the nearest integer. Then every sufficiently large integer is the sum of distinct elements of $A$.

## Source

- Proof: Star Fleet Math (Colin Snyder), `williamjblair/lean-proofs` @
  `4f915a323443bfb1709a6805a013812016dca88a`, `starfleet/erdos-254`
  (58 modules, 6835 LOC).
- Terminal theorem: `Erdos254.erdos_254` (`Research/Basic.lean`), statement
  pinned in `Research/Statement.lean` (`Erdos254.Statement`).
- Formal Conjectures target: `FormalConjectures/ErdosProblems/254.lean`
  (sha256 `a3899e51...36650`), adapter analysis in
  `evidence/statement-match.md`.

## What was checked

| # | Check | Observed result | Evidence |
|---|-------|-----------------|----------|
| 1 | Build from source, Lean 4.31.0, Mathlib `fabf563a`, serial (`LEAN_NUM_THREADS=1`, nice 19) | `lake build`: 8617 jobs, **rc=0**, wall **6m45s** (an earlier attempt killed by the resource guard is kept in `build-interrupted.log`, rc=143 — no error printed) | `evidence/build.log`, `evidence/build-interrupted.log` |
| 2 | Escape hatches (`sorry`, `admit`, `axiom`, `unsafe`, `native_decide`, `implemented_by`, `opaque`, `extern`) | 0 hits in `Research`, `Research.lean`, `Audit.lean`, `Adapter/FC254.lean`; 1 planted `sorry` in `Adapter/Controls.lean` (negative control) | `evidence/hygiene.txt`, `evidence/source-commit.txt` |
| 3 | Axiom audit `lake env lean Audit.lean` | `Erdos254.erdos_254` depends on exactly `[propext, Classical.choice, Quot.sound]`; rc=0 | `evidence/axioms.log`, `evidence/Audit.lean` |
| 4 | Formal Conjectures adapter (`Adapter/FC254.lean`) | proves `FC254.erdos_254` with the same three axioms (rc=0) | `evidence/adapter.log`, `evidence/adapter-olean.log`, `evidence/FC254.lean`, `evidence/statement-match.md` |
| 5 | Negative controls | planted `sorry` control reports `[propext, sorryAx, Classical.choice, Quot.sound]` (rc=0); negated conclusion rejected with type mismatch (rc=1) | `evidence/controls.log`, `evidence/controls-fail.log` |
| 6 | Independent kernel re-check (`leanchecker --fresh`) | **not attempted** for resource reasons on the shared machine | — |

## Statement match

Formal Conjectures states the problem with `distToNearestInt x = |x - round x|`,
`Set.Icc` counting and `¬ Summable` phase hypotheses, concluding
`∀ᶠ m in atTop, IsSumOfDistinct A m`. Starfleet states the same theorem with
`nearestIntegerDistance = min (Int.fract x) (1 - Int.fract x)`, `Finset.Icc`
counting, phase partial sums tending to `atTop`, and `IsComplete A`
(exists a threshold). The adapter proves each bridge (`abs_sub_round_eq_min`,
`ncard` = finite cardinality, nonnegative non-summable ↔ partial sums → ∞,
`IsComplete` ↔ eventually) and then applies `Erdos254.erdos_254`; see
`evidence/statement-match.md`.

## Limits

- Mathlib was reused from its prebuilt cache (`fabf563a`); it was not rebuilt
  from source. The Lean kernel/toolchain v4.31.0 is trusted.
- No independent `leanchecker --fresh` run over the imported environment.
- I did not review the mathematics line by line: this is a kernel replay and
  statement/adapter check of the formalization.

## Reproduction

See `evidence/environment.txt` for the toolchain, Mathlib revision, package
symlink setup and host. In `starfleet-verify/src/starfleet/erdos-254` with
`export PATH="$HOME/.elan/bin:$PATH"`:

```sh
LEAN_NUM_THREADS=1 lake build   # serial; RC 0
lake env lean Audit.lean                      # axioms
lake env lean Adapter/Controls.lean           # planted sorry control
lake env lean Adapter/ControlsFail.lean       # expected failure, rc=1
lake env lean Adapter/FC254.lean             # FC adapter
```

## Provenance

The mathematical proof and the Lean proof are Star Fleet Math's (Colin
Snyder). The independent replay, axiom audit, Formal Conjectures adapter and
this evidence package are mine. The problem is Erdős's, collected by Thomas
Bloom at erdosproblems.com; the Formal Conjectures statement is Google
DeepMind's (Apache-2.0).
