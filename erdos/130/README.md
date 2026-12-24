# Erdős #130: independent verification of the starfleet Lean solution

**Status: verified replay/audit (with limits below).** The problem as recorded
on erdosproblemaday.com and its Formal Conjectures statement is the
infinite-chromatic-number part; the clique-number question is not addressed by
the Lean proof.

## The problem

[erdosproblems.com/130](https://www.erdosproblems.com/130), verbatim:

> Let $A\subset\mathbb{R}^2$ be an infinite set which contains no three points on a line and no four points on a circle. Consider the graph with vertices the points in $A$, where two vertices are joined by an edge if and only if they are an integer distance apart. How large can the chromatic number and clique number of this graph be? In particular, can the chromatic number be infinite?

The page on erdosproblemaday.com states: "The chromatic number can be infinite:
there is an infinite general-position set whose integer-distance graph admits no
finite proper colouring. How large the *clique* number can be is not addressed
here." That matches the Formal Conjectures target and the starfleet theorem.

## Source

- Proof: Star Fleet Math (Colin Snyder), `williamjblair/lean-proofs` @
  `4f915a323443bfb1709a6805a013812016dca88a`, `starfleet/erdos-130`
  (9 research modules, 4729 LOC; `Research/*.lean`).
- Terminal theorem: `Erdos130.erdos130_infinite_chromatic`
  (`Research/Basic.lean`).
- Formal Conjectures target: `FormalConjectures/ErdosProblems/130.lean`
  (sha256 `2178ac63...6ce96`), mirror commit
  `d4399c9755950c03b62b547218037120d8d73865`; analysis in
  `evidence/statement-match.md`.

## What was checked

| # | Check | Observed result | Evidence |
|---|-------|-----------------|----------|
| 1 | Build from source, Lean 4.31.0, Mathlib `fabf563a`, serial `nice 19` | `lake build`: 8568 jobs, **rc=0**, wall **20:32** (a first attempt killed by the resource guard is kept in `build-interrupted.log`, rc=143 — no error printed) | `evidence/build.log` |
| 2 | Escape hatches (`sorry`, `admit`, `axiom`, `unsafe`, `native_decide`, `implemented_by`, `opaque`, `extern`) | 0 hits in `erdos-130/Research`, `Research.lean`, `Audit.lean` | `evidence/source-commit.txt` |
| 3 | Axiom audit `lake env lean Audit.lean` | `Erdos130.erdos130_infinite_chromatic` and `Erdos130.InfiniteAssembly.erdos130_infinite_chromatic_solution` depend on exactly `[propext, Classical.choice, Quot.sound]`; rc=0 | `evidence/axioms.log`, `evidence/Audit.lean` |
| 4 | Formal Conjectures adapter (`Adapter/FC130.lean`) | proves `FC130.erdos_130` with the same three axioms (rc=0 after an early failed draft kept in `adapter.log`); definition/statement bridge in `statement-match.md` | `evidence/adapter-olean.log`, `evidence/FC130.lean`, `evidence/statement-match.md` |
| 5 | Negative controls | planted `sorry` control reports `[propext, sorryAx, Classical.choice, Quot.sound]`; replacing the conclusion by `chromaticNumber ≠ ⊤` is rejected with a type mismatch (rc=1) | `evidence/controls.log`, `evidence/controls-fail.log` |
| 6 | Independent kernel re-check (`leanchecker --fresh`) | **not attempted** for resource reasons on the shared machine; recorded here, not claimed as a pass | — |

## Statement match

Formal Conjectures states
`∃ A : Set ℝ², A.Infinite ∧ InGeneralPosition A ∧ (IntegerDistancePlaneGraph A).chromaticNumber = ⊤`
with `InGeneralPosition = NonTrilinear ∧ NoFourConcyclic`. The starfleet
theorem states the same over `Point := ℝ × ℝ` with its own `GeneralPosition`
(no three collinear, no four concyclic) and `∀ k, ¬ HasKColoring A k`. The
adapter transports the statement across the coordinate identification
`ℝ × ℝ ≃ ℝ²` and bridges each definition; `evidence/statement-match.md` has
the full mapping and the exact FC quotes.

## Limits

- Mathlib was reused from its prebuilt cache (`fabf563a`); it was not rebuilt
  from source. The Lean kernel/toolchain v4.31.0 is trusted.
- No independent `leanchecker --fresh` run over the imported environment.
- The clique-number question of erdosproblems.com/130 is not addressed by the
  starfleet proof or by the Formal Conjectures statement.
- I did not review the mathematics line by line: this is a kernel replay and
  statement/adapter check of the formalization.

## Reproduction

See `evidence/environment.txt` for the toolchain, Mathlib revision, package
symlink setup and host. In `starfleet-verify/src/starfleet/erdos-130` with
`export PATH="$HOME/.elan/bin:$PATH"`:

```sh
lake build                                    # serial, niced; RC 0
lake env lean Audit.lean                      # axioms
lake env lean Adapter/Controls.lean           # planted sorry control
lake env lean Adapter/ControlsFail.lean       # expected failure, rc=1
lake env lean Adapter/FC130.lean              # FC adapter
```

## Provenance

The mathematical proof and the Lean proof are Star Fleet Math's (Colin
Snyder). The independent replay, axiom audit, Formal Conjectures adapter and
this evidence package are ours. The problem is Erdős's, collected by Thomas
Bloom at erdosproblems.com; the Formal Conjectures statement is Google
DeepMind's (Apache-2.0).
