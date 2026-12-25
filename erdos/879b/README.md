# Erdős problem #879 / OEIS A186736 computational extension

## Claim

Partial computational result: exact values of `G(n)` for `n = 10001..50000`, extending the published OEIS A186736 b-file and the prior 2501..10000 table.

## Definition

For `S ⊆ {1,...,n}` admissible when all distinct elements are pairwise coprime, define

`G(n) = max_{admissible S} sum_{a in S} a`.

The value `1` is always admissible and is included in the optimum.

## Documented frontier

- Erdős problem #879: https://www.erdosproblems.com/879
- OEIS A186736: https://oeis.org/A186736
- Published b-file (2500 terms): https://oeis.org/A186736/b186736.txt
- Linked PARI program: https://oeis.org/A186736/a186736.txt
- Linked Python program: https://oeis.org/A186736/a186736.py.txt
- Linked C++ program: https://oeis.org/A186736/a186736.cpp.txt

Published frontier checked on 2026-12-25: OEIS b-file ends at `n = 2500`, with `G(2500) = 455192`. No larger published table was found in the accessible OEIS page or linked files.

## Method

Adapted the OEIS-linked exact C++ min-cost-flow algorithm (`code/compute_range.cpp`, compiled to a local binary) to compute `G(n)` for ranges. The algorithm uses the documented reduction that an optimal set can be represented with numbers having at most two prime factors, one small prime `≤ sqrt(n)` and one large prime `> sqrt(n)`.

Cross-checks performed:

- Complete prefix `n = 1..2500` against the freshly fetched OEIS b-file: 0 mismatches.
- New range `n = 2501..10000` against the prior checked table: 0 mismatches.
- Independent Python exact implementation (`code/verify_exact.py`) for `n ≤ 500`: 0 mismatches.
- Extremal sets recovered by the independent Python implementation checked for pairwise coprimality and sum equality for sample `n`.
- Sample of 101 new values in `10001..50000`, including `50000`, checked with an independent compile of `code/a186736_fast.cpp`: 0 mismatches.

## Exact new results

- New range: `n = 10001..50000`
- `G(10001) = 5973222`
- `G(50000) = 123340388`
- Full new table: `results/G_10001_50000.txt` (40000 lines)
- Combined table: `results/G_1_50000.txt` (50000 lines)

Representative OEIS example checks:

- `n = 30`: set `{1, 11, 13, 17, 19, 23, 25, 27, 28, 29}` is pairwise coprime and sums to `193`.
- `n = 51`: set `{1, 13, 19, 23, 25, 29, 31, 37, 41, 43, 44, 47, 49, 51}` is pairwise coprime and sums to `453`.

## Verification logs

- Prefix comparison: `logs/prefix_check.txt` (2500 rows, 0 mismatches).
- Prior range comparison: `logs/new_range_check.txt` (7500 rows, 0 mismatches).
- Independent small exact check: `logs/verify_exact_sample.txt`.
- Extremal set check: `logs/verify_sets_sample.txt`.
- New sample check: `logs/verify_sample_check.txt` (101 values, 0 mismatches).
- Timing/memory: prefix 0.31s, max RSS 4004 KB; 2501..10000 7.97s, max RSS 4092 KB; 10001..50000 4m32.71s, max RSS 5368 KB.

## Limitations

- This is a computational extension, not a proof of the Erdős asymptotic questions.
- The fast method depends on the published algorithmic reduction; it was validated by prefix and independent sample checks, but the reduction itself is taken from the OEIS-linked implementation.
- No ILP or exhaustive subset verification was run for large `n`; independent exact verification is provided for small/sample `n`.
- Computation used a single thread with `nice 10`; maximum observed RSS remained below 4 GB.

## Novelty statement

The exact values for `n = 10001..50000` are not present in the accessible published OEIS b-file, which ends at `n = 2500`. This contribution provides a new reproducible exact table for that range and independent verification on its prefix and sample values.
