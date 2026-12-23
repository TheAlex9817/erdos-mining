# Erdős #1150: independent kernel verification of OpenAI's Littlewood solution

**Verdict, 2026-12-23 (UTC).** The Lean proof in `openai/math` at the commit the
problem page links (`adc7f1241b42e322a6451854ab7e4b4c146bf78a`, `Main.lean#L187`)
kernel-checks from source in this machine's Lean 4.34.1 against Mathlib
`d13f23b723b8a846827a245b89c10fc7d3f11612`: all 24 modules of the import cone of
`OAI.Analysis.Littlewood.Main` compile (9,315 lines, 0 errors), the main
declarations depend only on the standard axioms `propext`, `Classical.choice`,
`Quot.sound`, the fully elaborated `pp.all` statement is byte-identical to the
official comparator in `openai/math`, and I built an adapter that proves the exact
Formal Conjectures proposition `erdos_1150` from the kernel-checked theorem. The
mathematical result and the Lean proof are **OpenAI's**; the replay, the statement
match, the axiom audit and the adapter are mine.

## The problem

[erdosproblems.com/1150](https://www.erdosproblems.com/1150) (Hayman's 1974 list
4.31; the 1999 Budapest booklet 2.36). Is there a constant `c > 0` such that, for
all large `n` and every polynomial `P` of degree `n` with coefficients `±1`,
`max_{|z|=1} |P(z)| > (1+c) sqrt(n)`? Parseval gives `sqrt(n+1)` for free; the
question is whether real signs are forced a fixed fraction above that floor.
The answer is **NO**. The community database ([teorth/erdosproblems](https://github.com/teorth/erdosproblems))
still records the problem as `open (Lean)` -- a Lean solution exists, no human
signoff -- and erdosproblems.com no longer displays statuses.

## The formal statement verified

OpenAI's Lean proves, in `OAI/Analysis/Littlewood/Main.lean` (theorem `main`,
line 187), with `MainStatement` defined in `Model.lean`:

```lean
def littlewoodValue {N : ℕ} (ε : Fin N → ℝ) (z : ℂ) : ℂ :=
  ∑ k : Fin N, (ε k : ℂ) * z ^ (k : ℕ)

def IsRealSigning {N : ℕ} (ε : Fin N → ℝ) : Prop :=
  ∀ k, ε k = -1 ∨ ε k = 1

def MainStatement : Prop :=
  ∀ η : ℝ, 0 < η → ∃ N₀ : ℕ, 1 ≤ N₀ ∧ ∀ N : ℕ, N₀ ≤ N →
    ∃ ε : Fin N → ℝ, IsRealSigning ε ∧
      ∀ z : ℂ, ‖z‖ = 1 → ‖littlewoodValue ε z‖ ≤ (1 + η) * Real.sqrt N

theorem main : MainStatement
```

This is Theorem 1.1 of OpenAI's paper "Asymptotically minimal maxima of real
Littlewood polynomials" (family 076, 23 September 2026): for every `η > 0` and
every sufficiently large length `N` there is a `±1` signing whose Littlewood
polynomial has maximum modulus at most `(1+η) sqrt(N)` on the unit circle --
equivalently `lim m_N = 1` for the least normalized maximum. It implies the
negation of #1150 by one elementary line: given any `c > 0` take `η = c/2`; a
length-`N` Littlewood polynomial has degree `n = N-1`, and
`(1+c/2) sqrt(n+1) ≤ (1+c) sqrt(n)` once `n` is large, so no `c` works.

## What was checked

Everything ran in `/home/alexis/erdos1150-verify`, a Lake project pinned to
`leanprover/lean4:v4.34.1` and Mathlib `d13f23b7` (prebuilt Mathlib oleans reused
by symlinking the package, the same method as the #138/#604 verifications).
Logs are in `evidence/`.

| # | Check | Observed result | Evidence |
|---|-------|-----------------|----------|
| 1 | Source identity | Exported with `git archive adc7f124 lean/OAI/Analysis/Littlewood lean/ComparatorChallenges/AsymptoticallyMinimalLittlewood.lean` from the local clone of `openai/math`; commit `adc7f124` (2026-10-06, "Initial commit"), Littlewood tree sha1 `8ef35645...`, comparator blob sha1 `7323fc6a...` | `environment.txt` |
| 2 | Size and closure | Import cone of `OAI.Analysis.Littlewood.Main`: **24 modules, 9,315 lines**, all under `OAI/Analysis/Littlewood/`; the only external import is `Mathlib` (three sibling files of the directory, `FiniteFlatness`, `FlatnessModel`, `MinimizingFamily`, are outside the Main cone) | `closure-oai.txt`, `module-order.txt`, `imports.txt` |
| 3 | Hashes | sha256 of each of the 24 modules plus the comparator: 25 entries, aggregate sha256 `15a39f9c66e2e2baf66fc63e9bdbff0dfef61d875bf1256e72959afbc5482aeb` | `openai-1150-sha256.txt` |
| 4 | Escape scan | Zero code occurrences of `sorry`, `admit`, `axiom`, `unsafe`, `opaque`, `partial`, `extern`, `native_decide`, `implemented_by`, `maxHeartbeats`, `run_cmd`, `elab`, `macro`, `initialize`, `addDecl` in the 24 modules. The 4 regex hits are prose in comments/docstrings ("axiom" once, "partial" three times). A planted control file fires 9 hits, so the scan is live | `escape-scan.log` |
| 5 | Build | One module at a time in topological order, `nice -n 19`, memory-gated at 3500 MB available: **24/24 compiled, 0 errors, 376 s** | `build-summary.log`, `build-logs/` |
| 6 | Axiom audit | `#print axioms` on `main`, `almost_sign_sampler`, `round_sample_once`, `small_delta_budget`: each depends on exactly `[propext, Classical.choice, Quot.sound]` | `axioms-normal.log` |
| 7 | Statement match | `pp.all` output of `littlewoodValue`, `IsRealSigning`, `MainStatement` and `#check @main` from the solution build and from the comparator build: **IDENTICAL after whitespace collapse** (36 vs 36 normalised lines) | `solprobe.log`, `cmpprobe.log`, `statement-match.txt`, `compare_probes.py` |
| 8 | Comparator control | The comparator's own `main` is `sorry`-proved in the challenge file; `#print axioms` reports `[propext, sorryAx, Classical.choice, Quot.sound]`, so a missing proof would have been caught | `cmp-axioms.log` |
| 9 | Target adapter | `Target1150.lean` proves the exact Formal Conjectures proposition `erdos_1150` (`¬ ∃ c > 0, ∀ᶠ n, ∀ P : ℂ[X], ...`, copied verbatim from `FormalConjectures/ErdosProblems/1150.lean` at commit `064100a8...`) from `main`; its axioms are `[propext, Classical.choice, Quot.sound]` | `Target1150.lean`, `adapter-probe.log` |
| 10 | Statement equality | `example : Erdos1150Target.erdos_1150 = Upstream.erdos_1150 := rfl` compiles (empty log): the kernel checks the adapter's theorem has definitionally the same type as the vendored upstream proposition | `StatementEquality1150.lean`, `Upstream1150.lean`, `statement-equality.log` |
| 11 | Upstream control | The vendored upstream statement is `sorry`-proved, and `#print axioms` reports `[propext, sorryAx, Classical.choice, Quot.sound]` | `upstream-axioms.log` |
| 12 | Negative controls | A planted `sorry` reports `[sorryAx]`; the wrong bound shape (`(1+η)*N` instead of `(1+η)*sqrt N`) is rejected with a type mismatch; the weaker sign condition (`∀ k, |ε k| = 1`) is rejected with a type mismatch | `negative-controls.log` |
| 13 | Independent kernel re-check | `lake env leanchecker --fresh OAI.Analysis.Littlewood.Main` over the whole import closure (Mathlib included) was started at 2026-12-23T21:03:27Z and **stopped for machine resources** (SIGTERM, exit 143) by the coordinating agent while this shared 14 GB host was thrashing under parallel Lean jobs: **NOT COMPLETED**, neither a pass nor a failure of the closure. The checker's log is empty (0 bytes): it printed no failure output before it was stopped | `leanchecker-main.log`, `leanchecker-result.txt` |

Exact commands (from `/home/alexis/erdos1150-verify`; `PATH` starts with
`~/.elan/toolchains/leanprover--lean4---v4.34.1/bin`):

```bash
# export (in the openai/math clone)
git archive adc7f1241b42e322a6451854ab7e4b4c146bf78a \
  lean/OAI/Analysis/Littlewood \
  lean/ComparatorChallenges/AsymptoticallyMinimalLittlewood.lean | tar -x -C .../src
# build
./build1150.sh                        # 24 modules, serial, memory-gated
# probes
lake env lean -DautoImplicit=false -o .lake/build/lib/lean/SolProbe1150.olean SolProbe1150.lean
lake env lean -DautoImplicit=false -o .lake/build/lib/lean/CmpProbe1150.olean CmpProbe1150.lean
lake env lean -DautoImplicit=false -o .lake/build/lib/lean/Axioms1150.olean Axioms1150.lean
# adapter and controls
lake env lean -DautoImplicit=false -o .lake/build/lib/lean/Target1150.olean Target1150.lean
lake env lean -DautoImplicit=false -o .lake/build/lib/lean/StatementEquality1150.olean StatementEquality1150.lean
lake env lean -DautoImplicit=false -o .lake/build/lib/lean/Controls1150.olean Controls1150.lean   # expected to fail after the first control
# kernel re-check
lake env leanchecker --fresh OAI.Analysis.Littlewood.Main
```

## The adapter

`Target1150.lean` derives the Formal Conjectures proposition from `main`.
Given `c > 0`, take `η = c/2` and `N = n+1`, where `n` is large. The sampler
returns signs `ε : Fin (n+1) → ℝ` with `‖∑ ε_k z^k‖ ≤ (1+c/2) sqrt(n+1)` on
`‖z‖ = 1`. The polynomial `P = ∑ ε_k X^k` has degree exactly `n` and all
coefficients `±1`, and `P.eval z = littlewoodValue ε z`; since
`(1+c/2) sqrt(n+1) ≤ (1+c) sqrt(n)` eventually, the supremum over the unit
sphere is `≤ (1+c) sqrt(n)`, contradicting the assumed strict lower bound.
The statement is copied verbatim from Formal Conjectures (checked textually
against the pinned file, and the two copies are kernel-equal by `rfl` in
`StatementEquality1150.lean`).

## Honest scope and limits

- The theorem and the Lean proof are OpenAI's. This package is an independent
  replay and audit, not the authorship of the proof.
- No human expert has reviewed the formal proof or the paper here; this is a
  machine (kernel) verification. The community database still says `open (Lean)`.
- I verified the Lean, not the prose. The paper's Theorem 1.1 is the statement
  proved by `main`; the day write-up at erdosproblemaday.com reports seven
  hostile referee seats finding no gap in the paper and in the two-sided
  companion, and I cite that audit rather than repeat it.
- The 24-module cone imports `Mathlib` wholesale. In Lean 4.34 `--trust=0` no
  longer re-checks imported modules, so the source-level kernel check covers the
  proof itself; the separate `leanchecker --fresh` check of the cached Mathlib
  oleans (row 13) was started but stopped for resources and is honestly recorded
  as not completed.
- The adapter bridges `MainStatement` to the Formal Conjectures proposition with
  an elementary argument I wrote; the Formal Conjectures statement is the
  negation form `¬ ∃ c > 0, ...`, i.e. the answer NO.
- Runs on a shared 14 GB machine with other Lean jobs: serial, lowest priority,
  memory-gated; timings are not a benchmark.

Check: evidence, adapter sources, logs and a sha256 manifest are at
https://github.com/TheAlex9817/erdos-mining/tree/master/erdos/1150
(README.md has the exact commands).
