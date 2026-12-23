# Erdős #3 ($5000): independent verification replay

**Verdict, 2026-12-23 (UTC): PARTIAL verification only.** I independently
fetched the exact cited OpenAI commit, audited all 4,774 proof modules at
source, confirmed byte-identical statements under `pp.all`, kernel-checked the
elementary reduction chain `Results/Reciprocal.lean`, and compiled an adapter
that proves the exact Formal Conjectures `erdos_3` proposition from the
challenge statement using only the standard axioms. I did **not** complete the
full kernel replay of the 4,136-module proof cone: this machine (14 GiB RAM,
swap already full, one shared box) cannot finish it in a session, and I
interrupted the build after 65 of 4,774 modules. Consequently there is **no**
axiom audit of the final theorem and **no submission** to erdosproblemaday.com.

The mathematical theorem is **OpenAI's** ([OAI26]); the formal proof is
OpenAI's. Nothing here is mine, and nothing here is a claim on the prize. The
only verification that is mine is the set of checks below.

## The problem

[erdosproblems.com/3](https://www.erdosproblems.com/3), verbatim:

> If $A\subseteq \mathbb{N}$ has $\sum_{n\in A}\frac{1}{n}=\infty$ then must $A$
> contain arbitrarily long arithmetic progressions?

Formal Conjectures (`FormalConjectures/ErdosProblems/3.lean`, snapshot
`d4399c9`, 2026-12-21):

```lean
theorem erdos_3 : ∀ A : Set ℕ,
    (¬ Summable fun a : A ↦ 1 / (a : ℝ)) →
    ∃ᶠ (k : ℕ) in Filter.atTop, ∃ S ⊆ A, S.IsAPOfLength k
```

## The cited proof

`openai/math` at `adc7f1241b42e322a6451854ab7e4b4c146bf78a` ("Initial commit",
2026-10-06), `lean/OAI/Combinatorics/Progressions/`, with the challenge
statement in `lean/ComparatorChallenges/ErdosReciprocal.lean` and the final
theorem in `lean/OAI/Combinatorics/Progressions/Results/Conclusions.lean`
(`manuscriptReciprocalProgressionTheorem`, cited as line 38).

## What was checked, with commands and observed results

All Lean work reused the existing Lean 4.34.1 / Mathlib `d13f23b7` workspace
(the exact Mathlib commit pinned by the OpenAI repo), at
`/home/alexis/erdos604-verify/replay`. The OpenAI tree was copied
byte-identically (`diff -r` empty) from the exact-commit checkout.

| # | Check | Command | Observed result | Evidence |
|---|-------|---------|-----------------|----------|
| 1 | Exact commit | `git fetch --depth 1 origin adc7f124…`; `git rev-parse HEAD` | `adc7f1241b42e322a6451854ab7e4b4c146bf78a`, 2026-10-06 | `MANIFEST.sha256` |
| 2 | Size | `find … -name '*.lean' \| wc -l`; `cat … \| wc -l` | 4,774 files, 1,122,983 lines (matches the site's claim) | `source-audit.txt` |
| 3 | Hygiene | `grep -rnE '(sorry\|admit\|native_decide\|implemented_by\|extern\|unsafe\|opaque\|maxHeartbeats\|maxRecDepth)'` | 0 matches; 0 `axiom`, 0 `partial def`, 0 `set_option` | `source-audit.txt` |
| 4 | Import cone | `grep -rh '^import ' …` | only `Mathlib…` and sibling `OAI.Combinatorics.Progressions…`; 7,976 intra-tree imports; no other OAI area, no third-party package | `source-audit.txt` |
| 5 | Statement fidelity, definitions | `#print` under `pp.all` of `HasAP`, `reciprocalTerm`, `ReciprocalProgressionTheorem` from challenge vs solution `Model.lean` | byte-identical (`diff` empty) | `challenge-ppall.log`, `model-ppall.log`, `definitions-diff.txt` |
| 6 | Comparator config | read `ComparatorChallenges/ErdosReciprocal.json` | theorem `OAI.Erdos3.manuscriptReciprocalProgressionTheorem`, `definition_names: []`, permitted axioms exactly `propext`, `Quot.sound`, `Classical.choice`, `enable_nanoda: false` | README |
| 7 | Formal Conjectures adapter | `lean Adapter.lean` (see `adapter.lean`) | compiles; `erdos_3_of_reciprocalProgressionTheorem` depends on axioms `[propext, Classical.choice, Quot.sound]` only | `adapter-axioms.log` |
| 8 | Kernel check of the reduction chain | `lake build OAI.Combinatorics.Progressions.Results.Statements` | `Build completed successfully (8927 jobs)`; `#print axioms` of `dyadic_sum_le`, `reciprocal_sum_le_dyadic_tsum`, `summable_reciprocal_of_APFree`, `hasAP_of_not_summable_reciprocal` = `[propext, Classical.choice, Quot.sound]` | `reciprocal-axioms.log` |
| 9 | Negative control: axiom instrument | `#print axioms OAI.Erdos3.manuscriptReciprocalProgressionTheorem` on the challenge module | `[propext, sorryAx, Classical.choice, Quot.sound]` — the instrument does see an unproved theorem | `challenge-ppall.log` |
| 10 | Negative control: non-vacuity | compiled `not_summable_univ` (harmonic diverges) and `not_hasAP_empty` | both compile: the hypothesis of `erdos_3` is satisfiable and `HasAP` is not vacuous | `adapter-axioms.log` |
| 11 | Full kernel replay | `lake build OAI.Combinatorics.Progressions.Main` | **NOT COMPLETED**: interrupted after 65/4,774 modules; dozens of CPU-hours needed, 14 GiB RAM and full swap on this box | `build-progressions-partial.log`, `build-stats.txt` |

## What this does and does not establish

- **Established independently here:** the exact cited sources are what they
  claim to be; the tree is free of `sorry`/`axiom`/`native_decide`/`unsafe`/
  `extern`/`implemented_by`/`opaque`/`partial`/heartbeat overrides; the import
  cone is only Mathlib plus the tree itself; the challenge and solution
  statements for the three shared definitions are byte-identical under
  `pp.all`; the paper's Corollary 1.2 chain (`Results/Reciprocal.lean`) is
  kernel-accepted with only the three standard axioms; and the Formal
  Conjectures `erdos_3` proposition follows from the challenge statement by a
  compiled adapter that is itself axiom-clean.
- **Not established here:** kernel acceptance of the full 4,136-module proof
  cone, and therefore the axiom audit of `manuscriptReciprocalProgressionTheorem`
  in the solution. The erdosproblemaday.com write-up reports a complete replay
  (13,697 jobs, 14.3 h, `leanchecker --fresh` exit 0) on its own machine; that
  is **cited prose, not independently reproduced by me**.
- **Adapter caveat (honest):** `Set.IsAPOfLength` is not present in any Mathlib
  source snapshot available here (`d13f23b7`, `v4.35.0`, `56a0058`), so the
  adapter ports it with its evident meaning (exact `k`-term AP, positive step)
  and proves `HasAP A k ↔ ∃ S ⊆ A, IsAPOfLength S k` in both directions for
  `k ≥ 1`. The port could differ from the exact upstream definition in
  representation; the equivalence proof covers the semantics it states.

## Submission

**No submission was made.** The instructions reserve submission for a complete
verification, which this session did not reach; `claim=solved` would be
dishonest. The daily intake cap noted by the requester may also block new
submissions (HTTP 400), but I did not need to test it since I had nothing
complete to submit.

The pending submission URLs requested for checking were all 404 (checked
2026-12-23, after validating the URL format against a published submission):
`hn6d8d hykpfw t2vmv5 wertyv h2548z d2q668 vk5s6t pvkba6 mnsxz7 t2nvat
rmnywy` — see `submission-urls.txt`.

## Resume

The build is resumable: rerun
`nice -n 19 lake build OAI.Combinatorics.Progressions.Main` in
`/home/alexis/erdos604-verify/replay`; completed modules are cached. On a box
with more RAM (the site used ~30 GB for 4 parallel jobs), the remaining work is
tens of CPU-hours, after which `#print axioms manuscriptReciprocalProgressionTheorem`
and `leanchecker --fresh` would complete the audit.

## References

- [OAI26] OpenAI, *Quasipolynomial Bounds for Arithmetic Progressions*, 23 Sept
  2026, <https://github.com/openai/math>.
- Problem: <https://www.erdosproblems.com/3>; tracker:
  <https://erdosproblemaday.com/problem/3>; write-up:
  <https://erdosproblemaday.com/day/3-openai-reciprocal-sum-conjecture-refereed>.
- Formal Conjectures:
  <https://github.com/google-deepmind/formal-conjectures/blob/main/FormalConjectures/ErdosProblems/3.lean>.
