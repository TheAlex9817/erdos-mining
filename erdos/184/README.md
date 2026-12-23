# Erdős #184: independent kernel verification of OpenAI's linear cycle-and-edge decomposition

**Verdict, 2026-12-23 (UTC).** The Lean solution cited by the problem page
(`openai/math` at `adc7f124`, `lean/OAI/Combinatorics/CycleDecomposition/Main.lean#L207`)
kernel-checks from source in this machine's Lean 4.34.1 against Mathlib
`d13f23b7`: all 34 modules of its import closure compile, the main declarations
depend only on the standard axioms `propext`, `Classical.choice`, `Quot.sound`,
and the fully elaborated statement is byte-identical to the official
comparator challenge. I also built an adapter that proves the exact Formal
Conjectures proposition `erdos_184` from the kernel-checked theorem.
The mathematical result and the Lean proof are **OpenAI's**; the replay, the
statement match, the axiom audit and the adapter are mine. Nothing here is a
human referee's verdict.

## The problem

[erdosproblems.com/184](https://www.erdosproblems.com/184): any graph on $n$
vertices can be decomposed into $O(n)$ many edge-disjoint cycles and edges
(Erdős–Gallai). Single edges must be allowed (a forest has no cycle), and
$K_{3,n-3}$ shows that at least $(1+c)n$ parts are sometimes needed. The
community database (`teorth/erdosproblems`) records the problem as
`open (Lean)`: a Lean proof exists, unreviewed by a human. The
[erdosproblemaday write-up](https://erdosproblemaday.com/day/184-erdos-gallai-three-proofs-two-lean-replays-and-a-bridge)
reports that OpenAI's Lean proves its own formulation `OAI.ErdosGallai.MainStatement`,
while Formal Conjectures' `erdos_184` is an equivalent but different statement.

## The formal statement verified

`OAI/Combinatorics/CycleDecomposition/PrefixSelection.lean` defines

```lean
def MainStatement : Prop :=
  ∃ C : ℝ, 0 < C ∧ ∀ (n : ℕ) (G : SimpleGraph (Fin n)),
    ∃ k : ℕ, EdgeDecomposition G k ∧ (k : ℝ) ≤ C * n
```

with `EdgeDecomposition G k` = there are `parts : Fin k → Set (Sym2 V)`, each a
`CycleOrSingleEdge` (the edge set of a `Walk.IsCycle`, or a single edge of `G`),
pairwise disjoint, with union `G.edgeSet`. `Main.lean:207` proves
`theorem erdos_gallai : MainStatement`; the exact line is the one the problem
page links. This is every graph on `Fin n` decomposed into at most `C·n`
edge-disjoint cycles and edges, i.e. the Erdős–Gallai conjecture with an
absolute constant.

## What was checked

Commands run in `/home/alexis/erdos184-verify` (a Lake project pinned to
`leanprover/lean4:v4.34.1` and Mathlib `d13f23b7`, sources exported from
`openai/math` at `adc7f124`). Logs are in `evidence/`.

| # | Check | Observed result | Evidence |
|---|-------|-----------------|----------|
| 1 | Source identity | `git diff --stat 1581d4c adc7f124 -- lean/OAI/Combinatorics/CycleDecomposition lean/ComparatorChallenges/CycleDecomposition.lean` is empty: byte-identical at the cited commit and at the release commit | `environment.txt` |
| 2 | Export | `git archive adc7f124` of exactly those paths; 34 modules, 21,451 lines (the line count the day write-up reports) | `openai-184-sha256.txt` |
| 3 | Hashes | sha256 of each of the 35 Lean files and the comparator json (36 entries); manifest sha256 `46d53568…b673` | `openai-184-sha256.txt` |
| 4 | Hygiene | no `sorry`, `admit`, `axiom`, `native_decide`, `unsafe`, `extern`, `implemented_by`, `opaque` or `partial` in the 34 modules; the only hit in the tree is the comparator's own placeholder `sorry`. No `set_option`, `macro`, `elab`, `initialize`, `run_cmd` or `addDecl`; the only `include` commands (CollisionEstimates 386, 407) are ordinary variable inclusion, not escape hatches | this document; `grep` over the export |
| 5 | Import closure | 34 distinct imports: `Mathlib` plus 33 sibling `OAI.Combinatorics.CycleDecomposition.*` modules (Main is the root) | `imports.txt`, `module-order.txt` |
| 6 | Build | one module at a time in import order, `nice -n 19`, waiting for ≥4 GB MemAvailable, `lake env lean -o …` against Mathlib `d13f23b7`: **34/34 compiled, 0 errors, 865 s** | `build-summary.log`, `adapter/build184.sh` |
| 7 | Axiom audit | `#print axioms` on `erdos_gallai`, `main_cost_bound`, `decompositionCost_spec`: each depends on exactly `[propext, Classical.choice, Quot.sound]` | `axioms184.log` |
| 8 | Statement match | `pp.all` output of `MainStatement`, `CycleOrSingleEdge`, `EdgeDecomposition` from the solution and from `ComparatorChallenges/CycleDecomposition.lean` compiled separately: **byte-identical, 42/42 lines, sha256 `ab29f22a…4a18`**; the comparator's own `erdos_gallai` reports `sorryAx`, the solution's does not | `solprobe.log`, `cmpprobe.log`, `statement-match-summary.txt` |
| 9 | Target adapter | `Target184.erdos_184` proves the exact Formal Conjectures proposition (see below); `#print axioms` gives exactly the standard axioms | `adapter/Target184.lean`, `target-axioms.log` |
| 10 | Statement fidelity | `IsCycleOrEdge`, `IsDecomposition` and the `erdos_184` proposition are text-identical to the upstream Formal Conjectures sources after whitespace normalisation; the kernel accepts `Erdos184.erdos_184 = Upstream.erdos_184` by `rfl` against a vendored copy; and the fully elaborated (`pp.all`) type of the adapter theorem is byte-identical to the vendored copy after the namespace rename (28 lines, same sha256), while the proof terms differ (`erdos_184_of_main …` vs `sorryAx`) | `fc-copy-diff.log`, `statement-equality.log`, `target-statement-match.txt`, `adapter/Erdos184.lean` |
| 11 | Negative controls | planted `sorry` in the target statement reports `[propext, sorryAx, Classical.choice, Quot.sound]`; a constant-bound variant (`k ≤ C` instead of `k ≤ C·n`) is rejected with a type mismatch (`↑k ≤ C * ↑n` vs `↑k ≤ C`); a variant bounding by `f 0` instead of `f (Fintype.card V)` is rejected | `controls.log`, `controls-fail.log` |
| 12 | Independent kernel re-check | `leanchecker --fresh OAI.Combinatorics.CycleDecomposition.Main` over the whole import closure, Mathlib included: **not completed - stopped for resources**. Two attempts were terminated by the machine's external resource guard (attempt 1: `rc=143` SIGTERM at 2026-12-23T20:58:11Z; attempt 2 also stopped), always with an empty log: Lean never printed an error. Inconclusive, not a pass | `leanchecker-main-status.txt`, `leanchecker-main-result-attempt1.txt`, `leanchecker-main.log` |

## The adapter

`adapter/Target184.lean` proves the exact Formal Conjectures proposition
`erdos_184`:

```lean
theorem erdos_184 :
    ∃ f : ℕ → ℝ,
      (f =O[atTop] fun n : ℕ ↦ (n : ℝ)) ∧
      ∀ {V : Type*} [Fintype V] [DecidableEq V] (G : SimpleGraph V),
      ∃ (D : Finset G.Subgraph),
        (∀ H ∈ D, IsCycleOrEdge H.coe) ∧
        IsDecomposition G D ∧
        (D.card : ℝ) ≤ f (Fintype.card V)
```

from `OAI.ErdosGallai.erdos_gallai` (the proof is in
`adapter/Bridge184.lean`). The transport: relabel `V ≃ Fin |V|`, apply
`MainStatement` to the comap graph `G.comap e.symm`, and push each cycle walk
and each single edge forward along the injective homomorphism back to `G`.
Each part becomes a `G.Subgraph`: a cycle part `p.edgeSet` becomes
`(p.map e.symm).toSubgraph`, whose coefficient graph is connected (every vertex
of the cycle is reachable along a prefix of the walk) and 2-regular (each
vertex has a two-element neighbour set); a single edge becomes
`G.subgraphOfAdj`. Pairwise disjointness and the union transport along the
injective `Sym2.map`, and the part bound is `D.card ≤ k ≤ C·|V|` with
`f n = C·n`.

## Independent olean re-check: not completed (stopped for resources)

`leanchecker --fresh OAI.Combinatorics.CycleDecomposition.Main` (Lean's
reference kernel checker, re-verifying the olean files of the whole import
closure from scratch, Mathlib included) was attempted twice on this shared
14 GB machine and both runs were terminated by its external resource guard
(SIGTERM; attempt 1 ran 2026-12-23T20:29:07Z to 20:58:11Z with `rc=143`).
The log was empty on both attempts: Lean itself never printed an error.
The re-check is therefore **inconclusive - not a pass and not a failure**;
per the coordinator it was not restarted, to leave CPU and RAM to other
verifications. The kernel acceptance of these oleans by the build, and every
other check above, do not depend on it.

## What I did not verify (limits)

- **The prose proof.** I did not read the 32-page paper line by line. The
  [erdosproblemaday refereed write-up](https://erdosproblemaday.com/day/184-erdos-gallai-three-proofs-two-lean-replays-and-a-bridge)
  reports hostile AI referee seats finding no gap in the parts they checked
  (expository fixes only), and no human check on record. That audit is
  **cited**, not repeated here. What I checked is the formal artifact.
- **The Formal Conjectures module itself.** `FormalConjectures/ErdosProblems/184.lean`
  cannot be elaborated in the OpenAI environment: it needs Lean 4.36.0 and a
  different Mathlib pin than the proof. The statement match therefore rests on
  (a) a verbatim copy of the definitions and proposition, text-diffed against
  the upstream source, and (b) a kernel-checked `rfl` equality between the
  adapter's theorem and a vendored copy of the upstream statement. It is not an
  import of the original module.
- **The constant.** The proof gives no explicit value of `C`; it is
  ineffective, as the paper says. This verifies the existence statement, not a
  quantitative bound.
- **Mathlib from source.** Mathlib came from its official prebuilt cache; the
  `leanchecker --fresh` run re-checks its oleans, but I did not rebuild it from
  source.
- The OpenAI statement is equivalent to, but not syntactically the same as,
  Formal Conjectures' - the equivalence is bridged by the adapter above, not
  asserted by either repository.

## Files

- `README.md` - this document (exact commands and results)
- `body.txt` - submission text
- `links.txt` - sources
- `MANIFEST.sha256` - hashes of every file in this directory
- `evidence/` - logs, probes, hashes, environment
- `evidence/adapter/` - the adapter sources and build scripts
- `evidence/reference/` - upstream Formal Conjectures and comparator sources as read
