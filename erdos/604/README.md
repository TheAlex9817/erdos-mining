# Erdős #604 ($500): independent kernel verification of the weak pinned-distance proof

**Verdict, 2026-12-22 (UTC).** The weak form of Erdős #604 is proved, and I
independently replayed the formal proof from source: all 48 Lean modules compile
against Lean 4.34.1 and Mathlib `d13f23b7`, and the main declarations depend only
on the standard axioms `propext`, `Classical.choice`, `Quot.sound`. The exact
Formal Conjectures statement `erdos_604` follows from the kernel-checked theorem
through an adapter I wrote and checked here. The sharper `n/√log n` question is
untouched and remains open, so this verifies the answer to the first question,
not the whole problem statement.

The mathematical result is **OpenAI's** ([OAI26]). The verification below is
mine. Nothing here is a claim on the prize.

## The problem

[erdosproblems.com/604](https://www.erdosproblems.com/604), verbatim:

> Given $n$ distinct points $A\subset\mathbb{R}^2$ must there be a point $x\in A$
> such that \[\#\{ d(x,y) : y \in A\} \gg n^{1-o(1)}?\] Or even
> $\gg n/\sqrt{\log n}$?

The Formal Conjectures target for the first question
(`FormalConjectures/ErdosProblems/604.lean`, sha256
`672fba03…dce8e`, fetched 2026-12-22) is

```lean
theorem erdos_604 :
    ∀ ε : ℝ, 0 < ε → ∀ᶠ n : ℕ in atTop,
      (n : ℝ) ^ (1 - ε) ≤ (pinnedDistinctDistances n : ℝ)
```

with `pinnedDistinctDistances n = sInf {m | ∃ A : Finset ℝ², #A = n ∧
A.sup (distinctDistancesFrom A) = m}` and
`distinctDistancesFrom A x = #((A.erase x).image fun y => dist y x)`.

## What was checked, with commands and observed results

Source: `openai/math` at the cited release commit
`1581d4cbdd69a0faf34b2089614fe2a814316a6a` (2026-10-12), directory
`lean/OAI/Geometry/PinnedDistances`. Comparator:
`lean/ComparatorChallenges/PinnedDistances.lean` (theorem `OAI.WeakPinned.main`).

| # | Check | Command | Observed result | Evidence |
|---|-------|---------|-----------------|----------|
| 1 | Source identity | `git diff --stat 1581d4c HEAD -- lean/OAI/Geometry/PinnedDistances` | empty: byte-identical from the cited release to current `main` (`25d68c0`) | `environment.txt` |
| 2 | Size | `wc -l OAI/Geometry/PinnedDistances/*.lean` | 48 files, 15,879 lines | `openai-604-sha256.txt` |
| 3 | Hygiene | `grep -rEn '\b(sorry\|admit\|axiom\|native_decide\|unsafe\|extern\|implemented_by)\b'` | no hits (only prose comments containing the word "constant") | this document |
| 4 | Import closure | `grep -rh '^import ' …` | only `Mathlib` and sibling `OAI.Geometry.PinnedDistances.*` modules | this document |
| 5 | Prose statement | `pdftotext` of the 23 Sept 2026 paper | Theorem 1.1 and Corollary 1.2 match the Lean `main`/`pins` statements | paper §1 (cited) |
| 6 | Statement match | compile solution and comparator separately; `set_option pp.all true in #check main`, `#print` of `distanceFiber`, `k`, `richPairs`, `pairFraction`, `F` | **byte-identical** pp-all output for all six; the comparator's own `main` reports `sorryAx`, so the instrument can tell a placeholder from the proof | `statement-match.txt`, `statement-solution-pp.all.log`, `statement-comparator-pp.all.log` |
| 7 | Kernel replay | `taskset -c 0 lake build +OAI.Geometry.PinnedDistances.Pins` in a minimal project pinned to Lean 4.34.1 + Mathlib `d13f23b7` | **exit 0**, 48/48 modules compiled, 763.9 s summed module time, 8,971 Lake jobs (Mathlib came from its official prebuilt cache) | `build-48-modules.log` |
| 8 | Axiom audit | `lake env lean Axioms604.lean` | `main`, `mainStatement`, `pins`, `pinsStatement`, `exists_pin_eventually` each depend on exactly `[propext, Classical.choice, Quot.sound]` | `axioms-openai.log` |
| 9 | Target adapter | `lake env lean -o .lake/build/lib/lean/Target604.olean Target604.lean` then `lake env lean TargetAxioms.lean` | `erdos_604` (the exact Formal Conjectures proposition, definitions copied verbatim) compiles; it and `distances_card_eq` depend on exactly the standard axioms | `Target604.lean`, `axioms-adapter.log`, `adapter-compile.txt` |
| 10 | Negative controls | `lake env lean Controls604.lean` | planted `sorry` reports `[sorryAx]`; the wrong exponent shape `1+ε` is rejected with a type mismatch | `negative-controls.log` |

## Independent olean re-check: passed

`leanchecker --fresh OAI.Geometry.PinnedDistances.Pins` (Lean's reference
kernel checker, re-verifying the olean files of the whole import closure from
scratch, Mathlib included) ran on the same pinned environment from
**2026-12-22T23:44:26Z** to **2026-12-23T00:50:52Z** (1 h 6 m 26 s) and
**exited 0 with an empty log**. Every olean the kernel accepted is also
accepted by this independent checker.

## What I did not verify (limits)

- **The 27-page prose proof.** I did not read it line by line. The
  [erdosproblemaday refereed write-up](https://erdosproblemaday.com/day/604-openai-weak-pinned-distances-refereed)
  reports eight tool-equipped referee seats briefed to refute it, finding no
  gap; that audit is **cited**, not repeated here. What I checked is the formal
  artifact and its match to the official comparator statement.
- **The sharp second question `n/√log n`.** The paper proves nothing about it.
  It remains open.
- **Quantitative rates.** The proof gives no value of `n₀(ε)`; it is
  ineffective, as the paper states.
- **The MendozaLab compatibility port** that the Formal Conjectures file links
  as `formal_proof`. I did not replay it: it uses Lean 4.33.1 and a different
  Mathlib, with 26 compatibility-modified files. My adapter shows the exact
  Formal Conjectures statement follows directly in the original OpenAI
  environment, so the port is not needed for this conclusion. Its provenance
  claims are consistent with my checkout: 47/47 modules it includes match my
  source hashes, and it excludes `Pins.lean` explicitly.
- **Tcb.** Mathlib is used prebuilt from its official cache and the Lean kernel
  is trusted. I did not rebuild Mathlib from source.

## Reproduction

```sh
# Lean 4.34.1
curl -sSf https://elan.lean-lang.org/elan-init.sh | sh -s -- -y
elan toolchain install leanprover/lean4:v4.34.1

# minimal project pinned to the release's Mathlib
mkdir replay && cd replay
printf 'leanprover/lean4:v4.34.1\n' > lean-toolchain
# lakefile.toml: require mathlib @ d13f23b723b8a846827a245b89c10fc7d3f11612
lake update mathlib && lake exe cache get

# the 48 modules from openai/math @ 1581d4c
cp -r .../lean/OAI/Geometry/PinnedDistances OAI/Geometry/
taskset -c 0 lake build +OAI.Geometry.PinnedDistances.Pins   # exit 0

lake env lean Axioms604.lean        # standard axioms only
lake env lean SolProbe.lean         # pp.all statement of main + definitions
lake env lean CmpProbe.lean         # same, from the comparator (with sorry)
lake env lean -o .lake/build/lib/lean/Target604.olean Target604.lean
lake env lean TargetAxioms.lean     # adapter to the exact FC target
lake env lean Controls604.lean      # negative controls (expected to fail)
```

## Provenance

- Paper and Lean: OpenAI, *The weak pinned planar distance theorem*, 23 Sept
  2026, `openai/math` release commit `1581d4c`. The mathematical theorem is
  theirs; the [OAI26] label in the Formal Conjectures file is theirs.
- Source hashes of all 48 modules are in `evidence/openai-604-sha256.txt`;
  hashes of every file in this directory are in `evidence/MANIFEST.sha256`.
- Environment: AMD Ryzen 7 4800H, 14 GiB RAM, Linux x86_64, Lean 4.34.1
  (`5045d00`), Mathlib `d13f23b7`, Lake 5.0.0.

## Submission

- 2026-12-23 00:17 UTC: POST to https://erdosproblemaday.com/submit
  blocked, HTTP 400: "We're over the daily intake cap." (`response.html`,
  `submission-attempt.txt`).
- 2026-12-23 09:26 UTC: retried once; accepted, HTTP 200, submission id
  **`2j4j9t`** (`response_accepted.html`). Pending moderation; page
  `/submission/2j4j9t` was not yet live at acceptance time.
