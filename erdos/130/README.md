# Erdős #130: independent verification of the starfleet Lean solution

**Status: DRAFT.** Build, axiom audit and Formal Conjectures adapter are
pending on the shared build machine. Nothing below is a verified result yet.

## The problem

[erdosproblems.com/130](https://www.erdosproblems.com/130), verbatim:

> Let $A\subset\mathbb{R}^2$ be an infinite set which contains no three points on a line and no four points on a circle. Consider the graph with vertices the points in $A$, where two vertices are joined by an edge if and only if they are an integer distance apart. How large can the chromatic number and clique number of this graph be? In particular, can the chromatic number be infinite?

The formalization addresses the chromatic-number part only (as does the
Formal Conjectures target); the clique-number question is not addressed.

## Source

- Proof: Star Fleet Math (Colin Snyder), williamjblair/lean-proofs @
  `4f915a323443bfb1709a6805a013812016dca88a`,
  `starfleet/erdos-130` (9 modules, 4729 LOC).
- Terminal theorem: `Erdos130.erdos130_infinite_chromatic`
  (`Research/Basic.lean`).
- Formal Conjectures target: `FormalConjectures/ErdosProblems/130.lean`
  (sha256 `2178ac63...6ce96`), adapter analysis in
  `evidence/statement-match.md`.

## What was checked

| # | Check | Command | Observed result | Evidence |
|---|-------|---------|-----------------|----------|
| 1 | Build from source | `lake build` (serial, nice) | TBD | `evidence/build.log` |
| 2 | Escape hatches | `grep -rEn '\b(sorry\|admit\|axiom\|unsafe\|native_decide\|implemented_by\|opaque)\b'` | pending; source draft scan found no hits | `evidence/hygiene.txt` |
| 3 | Axiom audit | `lake env lean Audit.lean` | TBD | `evidence/axioms.log` |
| 4 | Statement match | `lake env lean Adapter/FC130.lean` | TBD | `evidence/adapter.log`, `evidence/FC130.lean` |
| 5 | Negative controls | planted `sorry`; reversed conclusion | TBD | `evidence/controls.log`, `evidence/controls-fail.log` |

## Statement match

Formal Conjectures states
`∃ A : Set ℝ², A.Infinite ∧ InGeneralPosition A ∧ (IntegerDistancePlaneGraph A).chromaticNumber = ⊤`
with `InGeneralPosition = NonTrilinear ∧ NoFourConcyclic` and
`IntegerDistancePlaneGraph` the integer-distance graph on the subtype `A`.
The starfleet theorem states the same over `Point := ℝ × ℝ` with its own
`GeneralPosition` (no three collinear, no four concyclic) and
`∀ k, ¬ HasKColoring A k`. The adapter (TBD) transports the statement across
the coordinate identification `ℝ × ℝ ≃ ℝ²` and bridges each definition; see
`evidence/statement-match.md` for the full mapping.

## Limits

- Mathlib is reused from its prebuilt cache; it was not rebuilt from source.
- TBD after runs.

## Reproduction

TBD after runs (exact toolchain and package setup will be recorded in
`evidence/environment.txt`).

## Provenance

The mathematical proof and the Lean proof are Star Fleet Math's
(Colin Snyder). The independent replay, axiom audit, statement adapter and
this evidence package are mine. The problem is Erdős's, collected by Thomas
Bloom at erdosproblems.com.
