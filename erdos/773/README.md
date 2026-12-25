# Erdős problem #773 / OEIS A390813 — square-Sidon frontier witnesses for n = 69..90

## Summary

Let `a(n)` be the largest size of `S ⊆ {1,...,n}` such that all unordered sums
`i^2 + j^2` (`i,j ∈ S`, `i ≤ j`, diagonals included) are distinct.  This is
OEIS A390813.  The live OEIS b-file (fetched 2026-12-25 UTC) has 68 terms,
ending `a(68) = 32` (SHA-256
`dce8e0faa57f6373f1f9fa7e33afe1b1819723cf3a3535b1e4d94ad62d056916`).

The package records:

- the published conditional exact frontier through 71:
  `a(69) = 32`, `a(70) = 33`, `a(71) = 33`, from the Erdos Problem a Day
  write-up dated 2026-08-12, conditional on the published A390813 prefix
  through 68 and its published N=69/N=71 exhaustive certificates;
- new explicit integer witness sets for every `n = 72..90`, certifying the
  lower bounds below;
- independent definition-level verification of every witness and of both
  published collision-support counts.

**Claim status: `partial`.**  We do **not** claim exact optimality for
`n = 72..90`, and the asymptotic question in Erdős #773 is untouched.

### Certified lower bounds (witness sets in `results/witnesses.json`)

| n | 69 | 70 | 71 | 72 | 73 | 74 | 75 | 76 | 77 | 78 | 79 | 80 | 81 | 82 | 83 | 84 | 85 | 86 | 87 | 88 | 89 | 90 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| lower bound `L(n)` | 32 | 33 | 33 | 33 | 34 | 34 | 35 | 35 | 35 | 35 | 35 | 36 | 36 | 37 | 37 | 37 | 37 | 37 | 38 | 38 | 38 | 39 |
| status | exact* | exact* | exact* | LB | LB | LB | LB | LB | LB | LB | LB | LB | LB | LB | LB | LB | LB | LB | LB | LB | LB | LB |

`*` exact conditional on the published OEIS A390813 prefix and the published
exhaustive certificates; our own certificates for 69..71 are the witnesses
(which are unconditional lower bounds).  For `n = 72..90` the only upper bound
recorded in `results/bounds_table.tsv` is the conditional monotonicity bound
`a(n) ≤ 33 + (n - 71)` from `a(71)=33`.

## Live sources checked (2026-12-25 UTC)

| source | finding |
|---|---|
| https://mathmining.xyz/ | `const RAW`: 1712 rows / 531 problems; two rows for 773: `hezj6x` (Tyler Holland, 2026-12-21, SOLVED, VERIFIED) and `s8smmw` (Adrian Tušar, 2026-11-27, PARTIAL, VERIFIED). Neither is in `const NOORIG` (160 entries). `thealex9817`: 91 rows total, 0 rows for 773 (no existing our ruby). |
| https://www.erdosproblems.com/773 | Open problem: largest Sidon subset of `{1,2^2,...,N^2}`, asks if size is `N^{1-o(1)}`. |
| https://oeis.org/A390813 | 68 terms ending `a(68)=32`; author Giorgos Kalogeropoulos (Nov 20 2025), extensions `a(43)-a(68)` from Christian Sievers (Nov 27 2025); last modified Dec 25 15:05 EST 2026. |
| https://oeis.org/A390813/b390813.txt | 68 data rows, n=1..68, SHA-256 `dce8e0...d056916`; snapshot in `results/oeis_A390813_b390813.txt`. |
| https://erdosproblemaday.com/problem/773 | Status OPEN. Full site write-up dated AUG 12, 2026: conditional `a(69)=32, a(70)=33, a(71)=33`; attempts `s8smmw` (2026-11-27, PARTIAL) and `hezj6x` (2026-12-21, SOLVED, asymptotic fixed power saving). |
| https://erdosproblemaday.com/day/773-square-sidon-frontier | Gives the N=69 and N=70 witnesses and reports 712 collision supports (21 triples, 691 quadruples) at N=69 and 764 (23 triples, 741 quadruples) at N=71. |

Machine-readable metadata and snapshot hashes: `results/sources.json`; command
log: `logs/01_sources.log`.

## What was verified

`code/verify_independent.py` is a pure-Python definition-level checker that does
not use the C search code.  It verifies:

1. the frozen b-file hash, row count, and `a(68)=32`;
2. the published N=69 witness (32 indices, 528 distinct sums) and N=70/71
   witness (33 indices, 561 distinct sums);
3. all 22 final witnesses for n=69..90: sorted, in range, no duplicate, all
   unordered square sums distinct, sizes matching the bounds table and monotone
   with increments ≤1;
4. direct reconstruction of collision supports at N=69 and N=71 matches the
   published counts (712 = 21+691, 764 = 23+741);
5. independent exact small-n search for n=1..18 matches the OEIS prefix.

The C exact checker additionally reproduces all OEIS terms `a(1)..a(36)`
(`logs/05_exact_small.log`), and the C validator rechecks every final witness
(`logs/04_validate_witnesses.log`).  Independent verifier output:
`logs/independent_verify.log` (ends `INDEPENDENT VERIFICATION PASS`).

## Method

- **C local search** (`code/sidon.c`, built by `code/build.sh`): maintains the
  exact pairwise-sum table of a valid square-Sidon subset; iterated local
  search with targeted conflict-removal kicks and randomised ruin/refill finds
  witnesses for n=72..90 (e.g. 35 at n=78, 38 at n=88, 39 at n=90).
- **SAT search** (`code/sat_encode.py`, `code/sat_solve.py`): encodes all
  minimal forbidden supports (3/4-element collision unions) plus a sequential
  cardinality counter, solved by the vendored CaDiCaL 3.1.1 at
  `../tools/bin/cadical`.  SAT calls supplied witnesses such as 34 at n=73, 35
  at n=75, 37 at n=82, 37 at n=83, 37 at n=84, 38 at n=87.  Calls targeting
  `L(n)+1` at plateaus returned `UNKNOWN` within 5–7 s timeouts (except
  several SAT improvements); no UNSAT proof was obtained.
- **Witness selection**: `results/witnesses.json` stores one valid witness per
  n=69..90 at size `L(n)` (some obtained by restricting a larger witness to
  `[n]`, which preserves validity).

## Reproduction

```sh
cd /home/alexis/Documentos/git/General/erdos/773
sh code/run_all.sh
```

This rebuilds `code/sidon`, runs `code/verify_independent.py`, validates all
final witnesses with the C checker, and re-runs exact small n=1..36.
Search logs are archived in `logs/03_local_search.log` and
`logs/03_sat_improvement.log`.

## Limitations

- Exactness of 69..71 is **conditional on published work** (OEIS prefix and
  Erdos Problem a Day exhaustive certificates); the N=69/N=71 exhaustive
  searches were not rerun here.
- For 72..90 only unconditional lower bounds are proved by explicit witnesses;
  no optimality proof and no UNSAT certificate for `L(n)+1` was obtained.
- No asymptotic progress on Erdős #773.  The frontier is a dated snapshot
  (2026-12-25); private or newer computations may differ.
