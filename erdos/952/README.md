# Erdős #952: independent kernel verification of the Gaussian moat proof

**Verdict, 2026-12-23 (UTC).** The Gaussian moat conjecture is proved: for every
finite step bound no infinite walk through distinct Gaussian primes stays
bounded, and every component of the bounded-step prime graph is finite with a
uniform bound. I independently replayed the formal proof from source: all 41
Lean modules of the import closure compile against Lean 4.34.1 and Mathlib
`d13f23b7`, and the main declarations depend only on the standard axioms
`propext`, `Classical.choice`, `Quot.sound`. The exact Formal Conjectures
statement `erdos_952` follows from the kernel-checked theorem through an adapter
I wrote and checked here. An independent `leanchecker --fresh` kernel recheck was
started but **did not complete**: it was stopped after 32 minutes by an explicit
resource decision on the shared machine, with no failure output.

The mathematical result is **OpenAI's** ([OAI26a]). The verification below is
mine. Nothing here is a claim on a prize.

## The problem

[erdosproblems.com/952](https://www.erdosproblems.com/952), verbatim:

> Is there an infinite sequence of distinct Gaussian primes $x_1,x_2,\ldots$ such that
> \[\lvert x_{n+1}-x_n\rvert \ll 1?\]

The site notes the problem is not actually Erdős's: it was raised by Basil
Gordon and Motzkin (the Gaussian moat problem). Erdős wrote that the answer is
"almost certainly negative"; OpenAI's September 2026 paper proves exactly that,
in the uniform form.

The paper ([OAI26a], abstract and Theorem 1.1) proves: *for every finite real D
there is a finite B_D such that every connected component of the graph of
Gaussian primes joined at distance at most D has at most B_D vertices; the bound
is independent of the starting prime and includes primes on the coordinate axes.
Consequently every sequence of distinct Gaussian primes whose successive
distances are at most D has at most B_D terms.* The bound is nonexplicit.

The Formal Conjectures target (`FormalConjectures/ErdosProblems/952.lean`,
Google DeepMind, Apache-2.0; local snapshot sha256
`f65dedc76ad53fbe4a7afa507726e41eab27236584ef34f3edfc7120d75f7423`) is

```lean
theorem erdos_952 :
  ¬ ∃ (x : ℕ → GaussianInt) (C : ℤ),
    Function.Injective x ∧
      ∀ n, Prime (x n) ∧ (x (n + 1) - x n).norm < C
```

with `Prime` the monoid prime element of `GaussianInt` and `norm` the
ℤ-valued Gaussian norm `a² + b²`.

## What was checked, with commands and observed results

Source: `openai/math` at the cited release commit
`adc7f1241b42e322a6451854ab7e4b4c146bf78a` (2026-10-06), directory
`lean/OAI/NumberTheory/GaussianMoat` (41 modules, 12,703 lines), main theorem
`OAI.GaussianMoat.fullMain` at `Main.lean:102`. Comparator:
`lean/ComparatorChallenges/GaussianMoat.lean` (same commit; theorem
`OAI.GaussianMoat.fullMain`, permitted axioms propext, Quot.sound,
Classical.choice).

| # | Check | Command | Observed result | Evidence |
|---|-------|---------|-----------------|----------|
| 1 | Source identity | `git hash-object` of each exported file vs `git rev-parse adc7f124:...` | 42/42 files match the exact commit blobs, 0 mismatches | `blob-provenance.txt`, `openai-952-sha256.txt` |
| 2 | Size | `wc -l OAI/NumberTheory/GaussianMoat/*.lean` | 41 files, 12,703 lines | `build-41-modules.log` |
| 3 | Hygiene | `grep -rEn '\b(sorry\|admit\|axiom\|native_decide\|unsafe\|extern\|implemented_by\|opaque\|partial)\b'` | no hits in the 41 modules | this document |
| 4 | Import closure | `grep -rh '^import '` | only `Mathlib` (once, in `Model.lean`) and 40 sibling `OAI.NumberTheory.GaussianMoat.*` modules; closure of `Main` = 41 modules | `imports.txt` |
| 5 | Prose statement | paper abstract and Theorem 1.1 vs `MainEndpoint`/`UniformEndpoint` in `Model.lean` | `MainEndpoint` = no injective irreducible sequence has all steps `dist ≤ D`; `UniformEndpoint` = for every D a uniform bound B on component sizes and on length of injective finite walks. Matches Theorem 1.1 (uniform component bound) and its no-infinite-walk corollary | paper §1 (cited, not re-proved) |
| 6 | Statement match | compile solution and comparator separately; `set_option pp.all true in #check/#print` of `MainEndpoint`, `UniformEndpoint`, `PrimeVertex`, `primeGraph`, `component`, `fullMain` | **byte-identical** pp-all output (both logs 170 lines, empty diff) | `statement-solution-pp.all.log`, `statement-comparator-pp.all.log`, `statement-match.txt` |
| 7 | Placeholder detection | `#print axioms OAI.GaussianMoat.fullMain` in the comparator | `[propext, sorryAx, Classical.choice, Quot.sound]`: the comparator's own `fullMain` is a `sorry`, so the instrument tells a placeholder from a proof | `axioms-comparator-sorry.log` |
| 8 | Replay build | serial `lake build +OAI.NumberTheory.GaussianMoat.Main`, one module at a time in topological order, `nice -n 10`, memory-guarded | **exit 0**, 41/41 modules built from source, 947 s summed module time; Mathlib from its prebuilt official cache | `build-41-modules.log`, `module-order.txt`, `build952.sh` |
| 9 | Axiom audit | `lake env lean Axioms952.lean` | `fullMain`, `finiteSieveEndpoint_proved`, `endpoints_of_finiteSieve` each depend on exactly `[propext, Classical.choice, Quot.sound]` | `axioms-openai.log`, `Axioms952.lean` |
| 10 | Target adapter | `lake env lean -o .lake/build/lib/lean/Target952.olean Target952.lean` then `lake env lean StatementCompare952.lean` | `Erdos952.erdos_952`, the exact FC proposition copied verbatim, compiles from `fullMain`; it depends on exactly `[propext, Classical.choice, Quot.sound]`; its pp.all type is byte-identical to the FC reference with `sorry` | `Target952.lean`, `FcRef952.lean`, `adapter-compile.txt`, `statement-compare.log` |
| 11 | Negative controls | `lake env lean Controls952.lean`; `lake env lean WrongShape952.lean` | planted `sorry` reports `[sorryAx]`; the reversed bound (`C < norm` instead of `norm < C`) is rejected: `mod_cast has type C ≤ norm ... but is expected to have type norm ≤ C` | `negative-controls.log`, `wrong-shape.log`, `Controls952.lean`, `WrongShape952.lean` |
| 12 | Kernel replay | `taskset -c 0 nice -n 19 lake env leanchecker --fresh OAI.NumberTheory.GaussianMoat.Main` (Lean's reference kernel checker re-verifying every olean of the closure, Mathlib included) | **NOT COMPLETED**: ran 32m 25s (2026-12-23T20:25:46Z to 20:58:11Z) and was stopped by an explicit resource decision on the shared machine (SIGTERM, exit 143). Log empty: the checker prints only on failure, and no failure had appeared. This is **not** a pass and no independent kernel pass is claimed | `leanchecker-main.log`, `leanchecker-result.txt` |

## What I did not verify (limits)

- **The independent kernel recheck is incomplete.** `leanchecker --fresh` over
  the whole closure was stopped by a resource decision after 32 minutes with an
  empty log. It neither passed nor failed; the oleans are accepted by the Lean
  kernel that produced them, not yet re-checked by the reference checker.
- **The prose proof.** I did not read the paper line by line. The
  [erdosproblemaday write-up](https://erdosproblemaday.com/day/952-openai-gaussian-moat-refereed)
  reports five AI referee seats briefed to refute it, finding no gap; that audit
  is **cited, not repeated** here. What I checked is the formal artifact, its
  statement match to the official comparator, and the derivation of the exact
  Formal Conjectures proposition.
- **The 12,703 lines of proof.** I verified that they compile, that no forbidden
  construct appears, and that the final theorem uses only standard axioms; I did
  not review the mathematical argument inside.
- **Nonexplicit bound.** `B_D` is not computed; the theorem is ineffective.
- **Mathlib and the kernel are trusted.** Mathlib is used prebuilt from its
  official cache; I did not rebuild Mathlib from source. The toolchain kernel is
  trusted.
- **Formal Conjectures.** FC marks the problem "research solved" but its own
  proof is still `sorry`; my adapter shows the exact FC proposition follows from
  the kernel-checked OpenAI theorem, it does not fix FC's file.

## Reproduction

```sh
# Lean 4.34.1 toolchain
export PATH=$HOME/.elan/toolchains/leanprover--lean4---v4.34.1/bin:$PATH

# project pinned to the release's Mathlib
mkdir replay && cd replay
printf 'leanprover/lean4:v4.34.1\n' > lean-toolchain
# lakefile.toml: require mathlib @ d13f23b723b8a846827a245b89c10fc7d3f11612
# (packages from Mathlib's official cache)

# the 41 modules from openai/math @ adc7f124
git archive adc7f1241b42e322a6451854ab7e4b4c146bf78a lean/OAI/NumberTheory/GaussianMoat \
  lean/ComparatorChallenges/GaussianMoat.lean lean/ComparatorChallenges/GaussianMoat.json | tar -x
# copy into OAI/NumberTheory/GaussianMoat and ComparatorChallenges/

./build952.sh                     # serial, nice, memory-guarded; exit 0
lake env lean Axioms952.lean       # standard axioms only
lake env lean SolProbe.lean        # pp.all statements (solution)
lake env lean CmpProbe.lean        # pp.all statements (comparator)
lake env lean -o .lake/build/lib/lean/Target952.olean Target952.lean
lake env lean -o .lake/build/lib/lean/FcRef952.olean FcRef952.lean
lake env lean StatementCompare952.lean
lake env lean Controls952.lean     # planted sorry -> sorryAx
lake env lean WrongShape952.lean   # expected to fail (wrong shape)
lake env leanchecker --fresh OAI.NumberTheory.GaussianMoat.Main  # long; was stopped here
```

## Provenance

- Paper and Lean proof: OpenAI, *Bounded-Step Walks on Gaussian Primes*, 26
  September 2026, `openai/math` commit `adc7f124`. The mathematical theorem and
  the Lean proof are theirs; the [OAI26a] label in the Formal Conjectures file
  is theirs.
- My work: the source export and hash provenance, the serial replay, the
  statement comparison against the official comparator, the axiom audit, the
  adapter to the exact Formal Conjectures proposition, the negative controls,
  and the attempted kernel recheck with its recorded stop.
- Source hashes of all 41 modules are in `evidence/openai-952-sha256.txt`;
  hashes of every file in this directory are in `MANIFEST.sha256`.
- Environment: AMD Ryzen 7 4800H, 14 GiB RAM (+ zram swap), Linux x86_64, Lean
  4.34.1 (`5045d00`), Mathlib `d13f23b7`, Lake 5.0.0.
