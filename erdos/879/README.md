# Erdős problem #879 / OEIS A186736 computational extension

## Claim

Partial computational result: exact values of `G(n)` for `n = 2501..10000`, extending the published OEIS A186736 b-file.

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

Published frontier checked: `G(2500) = 455192`. No larger published table was found in the accessible OEIS page/linked files.

## Method

Adapted the OEIS-linked exact C++ min-cost-flow algorithm (`code/compute_range.cpp`, compiled to a local binary) to compute `G(n)` for ranges. The algorithm uses the documented reduction that an optimal set can be represented with numbers having at most two prime factors, one small prime `≤ sqrt(n)` and one large prime `> sqrt(n)`.

Cross-checks performed:

- Complete prefix `n = 1..2500` against the published b-file: 0 mismatches.
- Independent Python exact implementation (`code/verify_exact.py`) for `n ≤ 500`: 0 mismatches.
- Extremal sets recovered by the independent Python implementation checked for pairwise coprimality and sum equality for sample `n`.

## Exact new results

- New range: `n = 2501..10000`
- `G(2501) = 455272`
- `G(10000) = 5972790`
- Full table: `results/G_2501_10000.txt` (7500 lines)
- Combined table: `results/G_1_10000.txt` (10000 lines)

Representative OEIS example checks:

- `n = 30`: set `{1, 11, 13, 17, 19, 23, 25, 27, 28, 29}` is pairwise coprime and sums to `193`.
- `n = 51`: set `{1, 13, 19, 23, 25, 29, 31, 37, 41, 43, 44, 47, 49, 51}` is pairwise coprime and sums to `453`.

## Verification logs

- Complete prefix comparison against OEIS b-file: `logs/prefix_check.txt` (2500 rows, 0 mismatches).
- New range comparison against checked-in table: `logs/new_range_check.txt` (7500 rows, 0 mismatches).
- Independent sample verification: `logs/verify_exact_sample.txt`, `logs/verify_sets_sample.txt`.
- Timing/memory: prefix `0.17s`, max RSS `4024 KB`; new range `3.91s`, max RSS `4152 KB` (`logs/prefix_time.txt`, `logs/new_range_time.txt`).

## Limitations

- This is a computational extension, not a proof of the Erdős asymptotic questions.
- The fast method depends on the published algorithmic reduction; it was validated by prefix and independent sample checks, but the reduction itself is taken from the OEIS-linked implementation.
- No ILP or exhaustive subset verification was run for large `n`; independent exact verification is provided for small/sample `n`.

## Novelty statement

The exact values for `n = 2501..10000` are not present in the accessible published OEIS b-file, which ends at `n = 2500`. This contribution provides a new reproducible exact table for that range and independent verification on its prefix and sample values.
