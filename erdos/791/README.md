# Erdős problem #791 — finite additive 2-bases: exact g(n) through n = 228 and bounds to n = 562

## Summary

Let `g(n)` be the minimum size of `A ⊆ {0,...,n}` with `{0,...,n} ⊆ A+A`
(minimal additive 2-basis, "minimal additive 2-basis size"). This package
records:

- **Published frontier.** OEIS A066063 (the sequence `g(n)`) has exact terms
  only through `n = 65` (`g(65)=14`, extension `a(51)-a(65)` by Paul Muljadi,
  Dec 04 2026). However, the dual postage-stamp sequence OEIS A001212 gives
  the exact maximal ranges `R(m)` of `m`-element bases through `R(25)=212`
  (Kohonen 2014; all extremal bases of lengths `k ≤ 24` are known). The
  standard duality `g(n)=min{m : R(m)≥n}` therefore already determines exact
  `g(n)` for all `n ≤ 212`.
- **New exact range (conditional on published `R(25)=212`):**
  `g(n) = 26` for every `n = 213..228`. The upper bound is witnessed by the
  explicit 26-element restricted basis from Kohonen (2014), Table 3
  (`k=25`, range 228); the lower bound is exactly the published `R(25)=212`
  (no 25-element basis covers 213). The new explicit witnesses and the full
  exact table `0..228` are in `results/exact_g_table.tsv` and
  `results/new_exact_witnesses.json`.
- **Bounds beyond 228 (not exact):** for `n = 229..562`, `26 ≤ g(n) ≤ U(n)`,
  where the upper bounds come from explicit restricted bases of sizes
  27..42 (Kohonen 2014, Table 3), ranges 244, 262, 280, 298, 316, 338, 360,
  382, 404, 426, 448, 470, 492, 514, 536, 562. See
  `results/bounds_table.tsv`.

**Claim status: `partial`.** General extremal ranges `R(m)` for `m ≥ 26`
are not known in the cited literature (only restricted ranges are known
there); our SAT/local searches did not settle whether a 26-element basis
covers 229 or whether `R(26)=228`. The asymptotic problem of Erdős #791 is
untouched.

### Main explicit witness (`n = 213..228`, size 26)

```
A = {0, 1, 3, 4, 6, 10, 13, 15, 21, 29, 37, 45, 53, 61, 69, 77, 85, 93,
     99, 101, 104, 108, 110, 111, 113, 114}
```

`A ⊆ {0,...,n}` for every `n ≥ 114`, `|A|=26`, and `A+A ⊇ {0,...,228}`;
the set is symmetric around 114 (`A = 114 - A`).

## What was independently verified

`code/verify_independent.py` is a pure-Python definition-level checker that
does not use the C search code. It verifies:

1. Frozen OEIS snapshots (SHA-256 recorded in `results/sources.json`):
   A066063 b-file `n=0..65`; A001212 b-file `i=1..24` ending `212`; the
   duality reproduces A066063 for `n ≤ 65` and derives `g(n)` for `n ≤ 212`.
2. All 41 explicit bases `m=2..42` in `results/bases_by_m.json`: sorted,
   distinct, contain 0 and 1, exact size `m`, and their pairwise sums cover
   every integer through the claimed range. For `m ≤ 25` the claimed range
   matches A001212(`m-1`); for `m ≥ 26` it is a certified lower bound.
3. Every new witness for `n=213..228`: size 26, contained in `[0,n]`, covers
   `[0,n]`; the lower bound `g(n) ≥ 26` uses `n > R(25)=212`.
4. The interval bounds table is contiguous over `n=0..562` with lower ≤ upper
   and every upper bound backed by an explicit basis.
5. Independent pure-Python exhaustive DFS reproduces `R(m)=A001212(m-1)`
   for `m=2..11` from the definition.

Independent verifier output: `logs/independent_verify.log` (ends
`INDEPENDENT VERIFICATION PASS`).

## Our own exhaustive check

`code/exact_dfs.c` is a complete backtracking search for `R(m)` (choose an
uncovered target with fewest feasible pairs, branch on missing elements,
prune by uncovered-pair budget, memoize failed selected masks). Single
thread, `nice -n 10`. It reproduced

```
R(2..14) = (2, 4, 8, 12, 16, 20, 26, 32, 40, 46, 54, 64, 72)
```

with feasible witnesses at `R(m)` and infeasible searches at `R(m)+1`;
this independently verifies the OEIS/A001212 values and `g(n)` through
`n=72` (log: `logs/02_exact_dfs.log`, e.g. `m=14, N=73`: 60,221,101 nodes,
74.24 s, max RSS 124 MB). We did not rerun the published `m=25, N=213`
exhaustive search (`R(25)=212` is taken from the cited literature).

## SAT and search attempts beyond 228

`code/sat_basis.py` encodes existence of a `k`-element basis covering
`[0,L]` (pair Tseitin variables, coverage clauses, Sinz sequential
at-most-k counter) and invokes the vendored CaDiCaL. Sanity checks
reproduce `k=11, L=46` SAT and `L=47` UNSAT in <1 s. Target calls for
`k=26, L=229` and `L=230` timed out (60 s and 120–150 s runs), returning
neither SAT nor UNSAT (`logs/03_sat_attempts.log`). A local simulated
annealing search from the `228` basis also failed to cover 229. Thus no
certificate for `R(26) > 228` and no optimality proof of `R(26)=228` were
obtained.

## Live sources checked (2026-12-25 UTC)

| Source | Finding |
|---|---|
| https://mathmining.xyz/ | `const RAW`: 1712 rows / 531 problems; 0 rows for 791. `const NOORIG`: 160 entries, no 791 key. `thealex9817`: 91 rows, 0 for 791. So #791 is not NOORIG and we have no existing ruby there (first-ruby eligible). |
| https://www.erdosproblems.com/791 | Open problem. Statement and bounds `(2.181...+o(1))n ≤ g(n)² ≤ (3.458...+o(1))n` (Yu 2015, Kohonen 2017); links OEIS A066063. |
| https://erdosproblemaday.com/problem/791 | OPEN. Attempts list: working report by this site dated Jul 27 2026, claim "independently verified the exact table g(n) for every 0≤n≤65; #791 remains open between the Yu and Kohonen asymptotic constants" (PARTIAL). Submissions page snapshot has 0 mentions of 791. |
| https://erdosproblemaday.com/report/791 | Gives the dual `R(k)`, records `R(1..13)=(0,2,4,8,12,16,20,26,32,40,46,54,64)`, and notes the known dual frontier `R(25)=212`. |
| https://oeis.org/A066063 (+ b-file) | Exact `g(n)` terms `n=0..65`, ending `a(65)=14`; `a(51)-a(65)` from Paul Muljadi (Dec 04 2026). |
| https://oeis.org/A001212 (+ b-file) | Postage stamp 2-stamp sequence, `i=1..24`, ending `212`; via the OEIS comment `g(n)=1+min{i:A001212(i)≥n}` it yields exact `g(n)` through `n=212`. |
| https://arxiv.org/abs/1403.5945 | Kohonen (2014), Tables 1–3: extremal bases for `k≤24` (all known, `R(25)=212`) and extremal restricted bases for `k=25..41`, giving explicit ranges 228..562 (lower bounds for general `R`) |

Snapshot hashes and machine-readable metadata: `results/sources.json`;
command log: `logs/01_sources.log`.

## Method

- Reconstructed Kohonen Tables 1–3 programmatically
  (`code/reconstruct_bases.py`), checking each basis and range directly.
- Built the exact `g(n)` table `n=0..228` with provenance labels
  (`exact_published_derived` for `n≤212`, `exact_new_conditional` for
  `213..228`), and interval lower/upper bounds `0..562`.
- Independent pure-Python verifier and separate C exhaustive DFS for small
  `m`; SAT sanity checks; attempted SAT search for `k=26`.

## Reproduction

```sh
cd /home/alexis/Documentos/git/General/erdos/791
sh code/run_all.sh
```

## Limitations

- `g(n)=26` for `n=213..228` is **conditional on the published exact value
  `R(25)=212`** (OEIS A001212 / Kohonen 2014); we did not redo the `k=25`
  exhaustive optimality proof, only verified the 26-element witness for 228.
  Conditional on that literature value, these exact values are new relative
  to the explicitly tabulated `g` frontiers (OEIS A066063 stops at 65;
  the Erdos Problem a Day report stops at 65).
- `n=229..562` are **bounds only**: lower bound 26, upper bounds from
  explicit restricted bases. Whether `R(26)` equals 228 or is larger is
  open in the cited literature and was not settled here (SAT timed out).
- The 26..42-element witnesses are the published Kohonen Table 3 bases
  (verified here), not newly discovered bases.
- No asymptotic progress on Erdős #791.
