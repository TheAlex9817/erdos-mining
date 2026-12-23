# Erdős #138 ($500): independent kernel verification of OpenAI's superexponential van der Waerden theorem

**Verdict, 2026-12-23 (UTC).** The Lean proof in `openai/math` at the commit the
problem page links (`adc7f124`) kernel-checks from source in this machine's
Lean 4.34.1 against Mathlib `d13f23b7`: all 115 modules compile, the main
declarations depend only on the standard axioms `propext`, `Classical.choice`,
`Quot.sound`, and I built an adapter that proves the exact Formal Conjectures
proposition `erdos_138` from the kernel-checked theorem. That proposition is
`W(k)^(1/k) → ∞` at `r = 2`, Erdős's $500 question as the problem page states
it. The mathematical result and the Lean proof are **OpenAI's**; the replay,
the statement match, the axiom audit and the adapter are mine. Nothing here is
a claim on the prize.

## The problem

[erdosproblems.com/138](https://www.erdosproblems.com/138), $500. Let `W(k)`
be the least `N` such that every 2-colouring of `{1, …, N}` contains a
monochromatic `k`-term arithmetic progression. The page asks to improve the
bounds, and in particular: prove that `W(k)^(1/k) → ∞`. The community
database (`teorth/erdosproblems`, copy in this repository) still records the
problem as `open (Lean)`, last updated 2025-08-31; erdosproblems.com no
longer displays statuses.

## The formal statement verified

OpenAI's Lean proves, in `OAI/Combinatorics/ProgressionColoring/Main.lean`:

```lean
theorem uniform_lower_bound :
    ∃ K : ℕ, ∀ k ≥ K, ∀ r ≥ 2,
      (k : ℝ) ^ ((1 / 100000 : ℝ) * k * (Nat.log 2 r : ℝ)) < (W r k : ℝ)

theorem kthRoot_tendsto {r : ℕ} (hr : 2 ≤ r) :
    Tendsto (fun k : ℕ => (W r k : ℝ) ^ (1 / (k : ℝ))) atTop atTop
```

with `W r k = sInf {N | 0 < N ∧ IsRamsey (Fin r) k N}` (the paper's `W_r(k)`;
`Nat.log 2 r = ⌊log₂ r⌋` for `r ≥ 1`). This is Theorem 1.1 of OpenAI's paper
"Quantitative Superexponential Bounds for van der Waerden Numbers" (23 Sept
2026): `W_r(k) > k^(c k ⌊log₂ r⌋)` with `c = 10⁻⁵` for every `r ≥ 2` and all
`k` past one absolute threshold, hence `W_r(k)^(1/k) → ∞` for each fixed `r`.
I read the paper's Theorem 1.1 statement myself in the repository's LaTeX
(the prose proof itself is not verified here; see the limits).

## What was checked

Commands run in `/home/alexis/erdos138-verify/replay` (a Lake project pinned
to `leanprover/lean4:v4.34.1` and Mathlib `d13f23b7`, with the sources copied
from `openai/math` at `adc7f124`). Logs are in `evidence/`.

| # | Check | Observed result | Evidence |
|---|-------|-----------------|----------|
| 1 | Source identity | `ProgressionColoring/` and `ComparatorChallenges/QuantitativeVanDerWaerden.lean` are byte-identical at `adc7f124` (the problem-page link, and the repository's initial commit) and at the release commit `1581d4c` (`diff -r` empty) | `environment.txt` |
| 2 | Size | 115 modules, 14,837 lines | `openai-138-sha256.txt` |
| 3 | Hashes | sha256 of every module + the comparator, 116 entries; manifest sha256 `2eb8d50e…e615c2` | `openai-138-sha256.txt` |
| 4 | Hygiene | no `sorry`, `admit`, `axiom`, `native_decide`, `unsafe`, `extern`, `implemented_by` in the 115 modules (only docstring prose contains the word "axiom"); no `set_option`, `macro`, `elab`, `initialize`, `run_cmd` or `addDecl` | this document; `evidence/` |
| 5 | Import closure | 188 distinct imports: Mathlib submodules, core `Lean.Elab.Tactic.Omega`, and sibling `OAI.Combinatorics.ProgressionColoring.*` only | `imports.txt` |
| 6 | Build | one module at a time in import order, `lake env lean -o …` against Mathlib `d13f23b7`: **115/115 compiled, 0 errors, 2008 s** | `build-summary.log` |
| 7 | Axiom audit | `#print axioms` on `uniform_lower_bound`, `uniform_lower_bound_floor`, `exists_uniform_lower_bound`, `kthRoot_tendsto`, `length_rate_tendsto`, `exists_cyclic_coloring`: each depends on exactly `[propext, Classical.choice, Quot.sound]` | `axioms-normal.log` |
| 8 | Statement match | `pp.all` output of `uniform_lower_bound` and of `MonoAP`, `HasMonoAP`, `IsRamsey`, `W` compared with `ComparatorChallenges/QuantitativeVanDerWaerden.lean` compiled separately: the comparator log is an **exact prefix** of the solution log after whitespace collapse (54 vs 164 normalised lines) | `solprobe.log`, `cmpprobe.log`, `statement-match.txt` |
| 9 | Target adapter | `Target138.lean` proves the exact Formal Conjectures proposition `erdos_138 : atTop.Tendsto (fun k => (W k : ℝ)^(1/(k : ℝ))) atTop` (Formal Conjectures definitions copied verbatim) from `kthRoot_tendsto`; axioms `[propext, Classical.choice, Quot.sound]` | `Target138.lean`, `Bridge138.lean`, `adapter-probe.log` |
| 10 | Negative controls | planted `sorry` reports `sorryAx`; the wrong coefficient (`1` instead of `1/100000`) is rejected with a type mismatch; the wrong limit shape (`W` without the k-th root) is rejected with a type mismatch | `negative-controls.log` |
| 11 | Independent kernel re-check | `lake env leanchecker --fresh OAI.Combinatorics.ProgressionColoring.Main` (re-checks the whole import closure from the oleans, Mathlib included): **exited 0 with an empty log**, 2026-12-23T09:50:29Z to 10:40:27Z (49 min 58 s). An earlier invocation with an unresolvable module name printed `uncaught exception: Could not find any oleans for: …` and exited nonzero, so the checker does report failure | `leanchecker-main.log` (empty), `leanchecker-main-result.txt` |
| 12 | Statement equality (bridge) | `example : Erdos138Target.erdos_138 = Upstream.erdos_138 := rfl` compiles: the adapter's theorem and the vendored Formal Conjectures proposition have definitionally equal types, checked by the kernel (`Upstream.erdos_138` is the FC proposition, `sorry`-proved as upstream statements are) | `StatementEquality138.lean`, `statement-equality.log` |
| 13 | Gate (attempted) | `lean_gate.py` with the bridge `Target138:Erdos138Target.erdos_138` against `Upstream.erdos_138`: the `leanchecker` replay step was OOM-killed on this 14 GB shared machine (8 GB peak, other agents running; several attempts). The gate did not print `RESULT: PASS`, so it is **not** counted as passed; the replay it would run is covered by row 11, and the bridge check by row 12 | `lean-gate-attempts.txt` |

## The adapter

`Bridge138.lean` copies the relevant Formal Conjectures definitions verbatim
(`Set.IsAPOfLengthWith`, `Set.IsAPOfLength`, `ContainsMonoAPofLength`,
`monoAP_guarantee_set`, `monoAPNumber`, `W`, from `FormalConjectures/ErdosProblems/138.lean`
and `FormalConjecturesForMathlib/Combinatorics/AP/Basic.lean`, sha256
`d594082c…652fa2` and `0b4811b4…60fde`, at commit `eb3ec81`) and proves:

```lean
theorem monoAP_guarantee_set_subset (k : ℕ) (hk : 1 ≤ k) :
    monoAP_guarantee_set 2 k ⊆ {N : ℕ | 0 < N ∧ IsRamsey (Fin 2) k N}
```

i.e. every monochromatic-progression guarantee for colourings of `{1, …, N}`
is a Ramsey property for colourings of `{0, …, N−1}`. Hence the Formal
Conjectures van der Waerden number is at least OpenAI's, and the divergence
of the k-th root transfers. `Upstream/Erdos138.lean` is the vendored
statement used as the bridge target.

## What I did not verify (limits)

- **The 25-page prose proof.** Not read line by line here. The
  [erdosproblemaday.com refereed write-up](https://erdosproblemaday.com/day/138-openai-superexponential-van-der-waerden-refereed)
  reports seven tool-equipped referee seats briefed to refute it, finding no
  gap in the proof of Theorem 1.1, and notes that the Lean proves weaker §3/§6
  counts than the paper prints. That audit is **cited, not repeated**. What I
  checked is the formal artifact, its axioms, and its match to the official
  comparator and to the Formal Conjectures statement.
- **The paper's sharper intermediate estimates.** OpenAI's own scope note
  (`lean/docs/160.md`) says they are not part of the formalization. The kernel
  certifies the theorem, not the prose.
- **Concrete numbers.** The theorem is a limit statement with an unspecified
  threshold `K`; it improves no concrete `W(k)` (the inequality only beats
  `2^k` for astronomically large `k`; the day page's threshold estimates are
  cited, not verified here).
- **The other Formal Conjectures variants** in `138.lean` (`prime`, `upper`,
  `quotient`, `difference`, `dvd_two_pow`, and the `W 1 = 1`, `W 2 = 3` tests):
  separate claims, not touched by this adapter. `variants.quotient` is marked
  open upstream. The OpenAI development does prove the corresponding
  boundary values on its own `W` (`W_one`, `W_two`, `W_one_color`), which I
  did not transfer.
- **The prose-to-Lean statement correspondence beyond Theorem 1.1 itself.**
- **The `erdosproblemaday.com` refereed audit and the OpenAI paper's
  authorship/origin claims.** Cited as the public record.

## Reproduction

- `openai/math` at `adc7f1241b42e322a6451854ab7e4b4c146bf78a` (the commit the
  problem page and Formal Conjectures link; the tree is unchanged at the
  release commit `1581d4cbdd69a0faf34b2089614fe2a814316a6a`).
- Lean `v4.34.1`, Mathlib `d13f23b723b8a846827a245b89c10fc7d3f11612`.
- The serial build driver and module order are in `evidence/` (`build138.sh`
  is kept in the private replay directory; the summary log with per-module
  timings is `evidence/build-summary.log`).

## Submission

See `submission-attempt.txt` and `response.html` (added after the attempt).
