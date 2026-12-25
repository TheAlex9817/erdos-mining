# Erdős problem #319 — new explicit lower bound: F(115..120) ≥ 58

**Label: PARTIAL.**  Beyond the previously verified frontier through
`N = 107` (`a(105)=a(106)=a(107)=56`), this package certifies a new explicit
58-term primitive signed reciprocal witness with maximum denominator 115.
Consequently `F(N) ≥ 58` for `N = 115, 116, ..., 120` (indeed for all
`N ≥ 115`).  This strictly raises the known lower bound from 56 to 58 at those
indices.  No exact value and no upper bound for `N ≥ 108` is claimed.

## Statement

For `A ⊆ {1, …, N}` and signs `δ_n ∈ {+1, −1}`, call `A` a primitive zero-sum
signed reciprocal set if

```
∑_{n ∈ A} δ_n / n = 0
```

and no nonempty proper subset `A' ⊊ A` satisfies `∑_{n ∈ A'} δ_n / n = 0`.
Let `F(N)` (called `a(N)` in OEIS A402839) be the largest cardinality of such
a set; the empty set is allowed, so `F(N) = 0` for `N ≤ 5`.  This is the
quantity of Erdős problem 319, tabulated as OEIS A402839.

## Method

1. **Frontier snapshot (2026-12-25 UTC).** `logs/fetch_frontier.sh` fetched
   and hashed erdosproblemaday.com/problem/319, submissions `gnhgrk` and
   `6prmya`, OEIS A402839 and its b-file (`a(1..71)`, `a(71)=39`),
   mathmining.xyz, and the public `jcorrochanoj/erdos-problems` `erdos-319`
   repository.  Facts are recorded in `logs/frontier_summary.txt` and
   `logs/frontier_notes.txt`.  `gnhgrk` is VERIFIED and gives exact values
   through `N = 107`, ending at 56; `6prmya` is PARTIAL (plateau formulas);
   MathMining RAW has no `thealex9817` rows for problem 319.
2. **Witness construction.** Starting from the prior verified 56-term
   `N = 105` witness (`results/witness_N105.json`, from gnhgrk's
   `N_105.json`), delete the term `-1/60` and insert the three terms
   `-1/69`, `-1/92`, `+1/115`.  The exact identity
   `-1/69 - 1/92 + 1/115 = -1/60` (since `20 + 15 - 12 = 23` over `1380`)
   preserves the zero signed reciprocal sum.  This gives 56 - 1 + 3 = 58
   distinct denominators, all ≤ 115.  The construction is recorded in
   `results/witness_derivation.txt` and stored as
   `results/witness_N115.json`.
3. **Exact witness verification.** `verify.py` checks distinct denominators,
   signs, exact rational sum, exact integer-scaled sum, and exact minimality
   (exactly two zero-sum subsets: empty and full) by a gcd-pruned integer
   subset-sum DP, with positive and negative controls.
4. **Active sets and attempted upper bounds (not claimed).**
   `code/active_filter.py` reproduced the p-adic active denominator sets for
   `N=108..120` (`logs/active_sets.txt`).  An adapted `bloques` solver
   (`code/upper_bound_solver.cpp`, with a memory-safe exact primitivity DP)
   was run on the `N=108` active set for size 57; the exhaustive run was
   stopped during a long tail before completing, so it provides no upper
   bound.  Partial logs are retained for transparency.

## Results

| N | certified lower bound | witness | verification |
|---|---|---|---|
| 115 | 58 | `results/witness_N115.json` | valid primitive zero-sum set (size 58) |
| 116 | 58 | same | same, denominators ≤115≤116 |
| 117 | 58 | same | same, denominators ≤115≤117 |
| 118 | 58 | same | same, denominators ≤115≤118 |
| 119 | 58 | same | same, denominators ≤115≤119 |
| 120 | 58 | same | same, denominators ≤115≤120 |

Witness terms written as `δ_n · n` (58 terms, max denominator 115):

```
1, -10, -11, -13, -17, -18, -19, -20, -21, -22, -24, -25, 26, -27, -28,
-30, -32, -33, 34, -35, -36, 38, -40, -42, -44, -45, -48, 51, -52, -54,
55, -56, -57, 63, -65, -66, 68, -69, -70, -72, 75, 77, -78, 80, -84, -85,
-88, 90, 91, -92, 95, -96, -99, 100, -102, -104, -105, 115
```

`results/table.tsv` lists the six verified lower-bound rows.  The prior
frontier table `results/prior_frontier_72_107.csv` is included for context
only and is not claimed as new.

## Verification

From the package root:

```bash
python3 verify.py
```

Expected output (saved in `logs/verify_output.txt`):

- positive control `[1,-2,-3,-6]` accepted;
- five negative controls rejected (wrong sign, nonprimitive union, duplicate
  denominator, denominator above N, invalid sign);
- all six rows `N=115..120` verified with `size=58` and
  `zero-sum-subsets=2 (empty and full only)`;
- `VERDICT: ALL_CHECKS_PASSED (6 lower-bound rows, N=115..120)`.

The exact identities behind the construction can be checked by hand:
`1/60 = 1/69 + 1/92 - 1/115`, and the base 56-term witness is the prior
verified `N=105` witness with all denominators ≤105.

## Limitations

- **Lower bound only.** This package certifies `F(N) ≥ 58` for `N=115..120`;
  it does **not** determine `F(N)` (upper bounds are missing).  `F(N)` for
  `N=108..114` is not claimed either; the new witness has denominator 115 and
  is invalid below `N=115`.
- **Upper-bound attempts incomplete.** Exhaustive `K=57` searches at `N=108`
  were attempted with the adapted `bloques` solver but stopped in a long tail
  before reaching `INFEASIBLE` (partial logs
  `logs/attempt_N108_forced_partial.txt`,
  `logs/attempt_full_active108_K57.txt`).  No `FOUND` witness and no
  `INFEASIBLE` proof resulted; none is claimed.  Values for
  `N=110,112,114,115,117,119,120` were not certified by exhaustive search.
- **No independent upper-bound reproduction / no formalization.** The adapted
  solver's structural block-lemma and dominance reductions are not formalized;
  `verify.py` checks only the explicit witness and its minimality.
- **No asymptotic claim.** Nothing is claimed about the asymptotic behaviour
  of Erdős problem 319.

## Novelty and context

The new fact is the explicit primitive 58-term witness, yielding
`F(N) ≥ 58` for `N=115..120`, strictly above the prior monotone bound 56 from
the verified frontier ending at `N=107`.  Prior frontier:
`https://erdosproblemaday.com/submission/gnhgrk` (Javier Corrochano,
2026-12-24, VERIFIED) and public source
`https://github.com/jcorrochanoj/erdos-problems/tree/main/erdos-319`; OEIS
A402839 lists terms through `a(71)=39`; `6prmya` proves only local plateau
formulas.  The base 56-term witness and prior values are attributed to that
frontier, not presented as new.  Novelty was checked on 2026-12-25 against
those URLs and MathMining RAW; no wider literature search was done.

## Files

```
319/
├── README.md, body.txt, manifest.sha256, verify.py
├── code/
│   ├── active_filter.py
│   ├── README.md
│   └── upper_bound_solver.cpp
├── results/
│   ├── table.tsv
│   ├── witness_N115.json
│   ├── witness_N105.json
│   ├── witness_derivation.txt
│   ├── active108.txt
│   └── prior_frontier_72_107.csv
└── logs/
    ├── README.md, commands.txt, build_solver.txt
    ├── fetch_frontier.sh, frontier_fetch.txt,
    │   frontier_notes.txt, frontier_summary.txt
    ├── active_sets.txt, active_equality_check.txt
    ├── verify_output.txt
    ├── attempt_N108_forced_partial.txt
    └── attempt_full_active108_K57.txt
```

`claim=partial`
