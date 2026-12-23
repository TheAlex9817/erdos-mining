# Erdős #968: independent kernel replay of OpenAI's positive lower density of large prime gaps, with a Formal Conjectures adapter

**Verdict, 2026-12-23.** The Lean proof linked from the problem page kernel-checks
from source on this machine: in Lean 4.34.1 against Mathlib `d13f23b7`, all 56
modules of the import closure of `OAI/NumberTheory/PrimeGaps/RatioCorollary.lean`
compile, and the main theorem depends only on the standard axioms
`propext`, `Classical.choice`, `Quot.sound`. The fully elaborated `pp.all`
statement of the theorem and of all six definitions it rests on is identical to
the official comparator. I also built an adapter that proves the exact Formal
Conjectures proposition `Erdos968.erdos_968` from the kernel-checked theorem.

The theorem and the Lean proof are **OpenAI's**. The replay, the statement
match, the axiom audit and the adapter are mine. Nothing here is a submission
to any site; I did not push or post anything.

## The problem

[erdosproblems.com/968](https://www.erdosproblems.com/968). With `pₙ` the `n`th
prime and `uₙ = pₙ/n`: does the set of `n` with `uₙ < uₙ₊₁` have positive
(lower) density? Erdős and Prachar proved the corresponding statement for the
decreasing set and asked about the increasing one. The problem tracker records
it as **open (Lean)**: a Lean solution exists, with no human signoff yet.

## The formal statement replayed

OpenAI's `OAI/NumberTheory/PrimeGaps/RatioCorollary.lean:30` (the line the
problem page links) proves

```lean
theorem large_gaps_and_ratio_density :
    (∀ C : ℝ, 0 < C →
      ∃ c : ℝ, 0 < c ∧ ∃ N₀ : ℕ, ∀ N : ℕ, N₀ ≤ N →
        c * (N : ℝ) ≤ ((LargePrimeGaps.largeGapIndices C N).card : ℝ)) ∧
    0 < lowerAsymptoticDensity ratioIncreaseIndices
```

whose second component answers the question and whose first is the stronger
statement that for every fixed `C` a positive proportion of prime gaps exceed
`C · log p`. The paper's Theorem 1.1 and Corollary 1.2 state exactly these; the
paper is `preprints/Positive-lower-density-of-large-prime-gaps-September-25-2026`.

## What was checked

Commands run in `/home/alexis/erdos968-verify` (outside this repository), on the
`git archive` export of `openai/math` at
`adc7f1241b42e322a6451854ab7e4b4c146bf78a` (the repository's initial commit,
2026-10-06). Evidence is in `evidence/`.

| # | Check | Observed result | Evidence |
|---|-------|-----------------|----------|
| 1 | Source identity | `git archive adc7f124` export of the whole tree; the target is `OAI/NumberTheory/PrimeGaps/RatioCorollary.lean` (main theorem at line 30) | `environment.txt` |
| 2 | Size | 56 modules, 22,533 lines | `module-lines.txt`, `module-order.txt` |
| 3 | Hashes | sha256 of the 56 modules + `ComparatorChallenges/PrimeGaps.lean`, 57 entries; manifest sha256 `50053f7b4b1ed8b0119216e2b9dca16e9d742cd8a7e4eb6829dfe990f37f75ea` | `openai-968-sha256.txt` |
| 4 | Import closure | only `Mathlib` (4 modules import it directly) plus sibling `OAI.NumberTheory.PrimeGaps.*` modules; no other external dependency | `imports.txt`, `closure.py` |
| 5 | Build | one module at a time in import order, `nice -n 19 lake env lean -o …`, waiting for free memory: **56/56 compiled, 0 errors, 2322 s**; every per-module log empty | `build-summary.log`, `build-logs/` |
| 6 | Hygiene | no `sorry`, `admit`, `axiom`, `native_decide`, `unsafe`, `implemented_by`, `extern`, `opaque`, `partial`, `set_option`, `macro`, `elab`, `syntax`, `initialize`, `run_cmd`, `addDecl`, `#eval` in the 56 modules; 6 uses of `decide` | `hygiene.log` |
| 7 | Axiom audit | `#print axioms` gives exactly `[propext, Classical.choice, Quot.sound]` for `large_gaps_and_ratio_density`, `positive_lower_density_prime_ratio_increases`, `LargePrimeGaps.main`, `siegelWalfisz`, `bombieriVinogradov`, and the adapter `Erdos968.erdos_968` | `axioms.log`, `solprobe.log` |
| 8 | Statement match | `pp.all` blocks of `prime`, `largeGapIndices`, `primeAt`, `initialCount`, `lowerAsymptoticDensity`, `ratioIncreaseIndices` and of the theorem type: **7/7 identical** between solution and `ComparatorChallenges/PrimeGaps.lean` | `statement-match.txt`, `solprobe.log`, `cmpprobe.log` |
| 9 | Adapter | `Target968.lean` proves FC's `Erdos968.erdos_968` (FC's `u` and `Set.lowerDensity` copied verbatim from formal-conjectures at `90d18f66`); axioms standard | `Target968.lean`, `Upstream968.lean`, `Density.lean`, `fc-968.lean`, `fc-Density.lean` |
| 10 | Statement equality | `example : (0 < {n \| Erdos968.u n < Erdos968.u (n+1)}.lowerDensity) = (0 < {n \| Upstream.Erdos968.u n < Upstream.Erdos968.u (n+1)}.lowerDensity) := rfl` compiles, as does `example : Erdos968.u = Upstream.Erdos968.u := rfl` | `SolProbe.lean` |
| 11 | Negative controls | planted `sorry` reports `[sorryAx]`; the wrong shape is rejected: `Type mismatch: erdos_968 has type 0 < {n \| u n < u (n+1)}.lowerDensity but is expected to have type 0 < {n \| u n > u (n+1)}.lowerDensity` (exit 1) | `negative-controls.log`, `solprobe.log`, `negative-control2.log` |
| 12 | Independent kernel re-check | **NOT RUN**: `leanchecker --fresh` was skipped for resource reasons on this shared 14 GB machine (the original task allowed it "if feasible"; the coordinating agent instructed to skip). Recorded, not claimed | `leanchecker-NOT-RUN.txt` |

## The adapter

Formal Conjectures states the problem as

```lean
noncomputable def u (n : ℕ) : ℝ := (n.nth Nat.Prime : ℝ) / (n + 1)
theorem erdos_968 : 0 < {n : ℕ | u n < u (n + 1)}.lowerDensity
```

with `Set.lowerDensity` the liminf of `|S ∩ [0,b)| / b`. OpenAI's development is
1-based and uses `lowerAsymptoticDensity`, the supremum of the eventual lower
bounds `initialCount A N / N`. `Target968.lean` bridges the two:

* `bridge.mem_iff`: `n` is in FC's set exactly when `n + 1` is in OpenAI's
  `ratioIncreaseIndices` (the denominators agree after the cast lemmas
  `((n+1 : ℕ) : ℝ) = n + 1` and `((n+1+1 : ℕ) : ℝ) = n + 1 + 1`);
* `bridge.initialCount_eq`: FC's numerator `|S ∩ [0,N)|` equals OpenAI's
  `initialCount` at `N`, via the shift `n ↦ n+1` bijection `[0,N) → [1,N]`;
* from `0 < sSup` of the eventual-lower-bound set, an element `d > 0` with
  `d ≤ initialCount N / N` eventually exists, and `d ≤ liminf` follows by the
  definition of `liminf` as the supremum of eventual lower bounds.

## Limits

* Mathlib `d13f23b7` was reused prebuilt (oleans); I did not rebuild Mathlib.
* No independent `leanchecker --fresh` replay was run (row 12). Lean's own
  kernel checked every declaration during compilation, but that is the same
  kernel, not an independent re-check.
* I replayed the Lean proof, not the prose paper. The mathematical theorem and
  its printed proof were read by the erdosproblemaday.com refereed write-up
  (AI seats, cited not repeated); I did not verify the paper line by line.
* The comparator challenge is itself `sorry`-proved by construction; only its
  statement was compared.
* Only `Erdos968.erdos_968` is proved by the adapter. The four variant
  statements in the same FC file are separate claims with their own proofs and
  are not addressed here.
* One machine, one toolchain (`v4.34.1`), one Mathlib commit, one OpenAI commit.

## Exact commands

```bash
# export (from the openai/math clone that contains the commit)
git archive adc7f1241b42e322a6451854ab7e4b4c146bf78a | tar -x -C /home/alexis/erdos968-verify/openai-math-adc
# closure
python3 closure.py OAI.NumberTheory.PrimeGaps.RatioCorollary   # -> module-order.txt
# replay project (symlinks prebuilt Mathlib d13f23b7 from another replay)
./setup-replay.sh
# serial build, memory-guarded
./build968.sh
# comparator, probes, axioms, adapter (one Lean at a time)
./compile.sh ComparatorChallenges.PrimeGaps
./compile.sh Verify.Target968
./compile.sh Verify.SolProbe
./compile.sh Verify.CmpProbe
python3 compare-probes.py logs/solprobe-compile.log logs/cmpprobe-compile.log
```

`evidence/build-verify.log` records the final compile status lines. The full
work directory, including 56 empty per-module build logs, is
`/home/alexis/erdos968-verify` on the verifying machine; everything needed to
re-derive the result is in this directory.
