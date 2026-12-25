# Erdős problem #1110 / OEIS A401291 — computational extension to n = 200,000

## Claim

Partial computational extension: exact values of A401291(n) for n = 1..200,000,
with a witnessing antichain partition for every n and independent verification.
This extends the OEIS b-file (n <= 10000) and our earlier package `erdos/1110`
(n <= 100000) by 100,000 new terms (n = 100001..200000).

## Definition

A401291(n) is the maximum possible smallest part in a partition of n into
3-smooth numbers (numbers of the form 2^a 3^b, a,b >= 0) such that no part
divides another (pairwise divisibility-incomparable, an antichain). Equivalently,
a(n) = max m such that n can be written as a sum of 3-smooth numbers all >= m
with no one dividing another. A401291(n) = n iff n is 3-smooth (OEIS A003586).

## Documented frontier

- OEIS A401291: b-file n = 1..10000 (https://oeis.org/A401291 ,
  https://oeis.org/A401291/b401291.txt), last terms a(9997)=1024, a(9998)=972,
  a(9999)=2187, a(10000)=1296 (checked 2026-12-25).
- Erdős problem #1110: https://www.erdosproblems.com/1110
- Our earlier package `erdos/1110` covers n <= 100000.
- Related: A003586 (3-smooth numbers), A355915 (number of such partitions).

## Method

For each n we try candidate minimums m in decreasing order among 3-smooth
numbers <= n. For a fixed m, a depth-first search over 3-smooth parts p with
m < p <= n that are divisibility-incomparable with m and with every chosen part
checks whether some subset sums to n - m. The first feasible m (largest) is
a(n); the chosen subset plus m is the witness. Minimality follows because all
larger 3-smooth candidates were tried and failed.

Complexity: 3-smooth values up to 200000 number about 200, so each search is
small. Single-threaded CPython, `nice -n 10`; total runtime 7666.7 s.

Implementation: `code/compute_a401291.py`. Command used:
```
nice -n 10 python3 code/compute_a401291.py 200000 results/a_values.tsv results/witnesses.jsonl
```

## Exact results

- Range: n = 1..200000.
- Checkpoints: a(10000)=1296, a(50000)=3456, a(100000)=6912, a(150000)=10368,
  a(200000)=13824; maximum value 196608 at n=196608 (3-smooth n gives a(n)=n).
- Full table: `results/a_values.tsv` (200000 lines, `n<TAB>a(n)`).
- Witnesses: `results/witnesses.jsonl` (one JSON record per n: n, a, witness list).

## Independent verification

`independent_verification/verify.py` (independent implementation; `logs/verify.log`):
- prefix n=1..10000 vs OEIS b-file: 10000 terms, 0 mismatches;
- all 200000 witnesses checked (parts 3-smooth, pairwise incomparable, sum = n,
  minimum = a(n)): 0 bad;
- minimality rechecked at 44 checkpoints (every 5000 plus n=1,2,199999,200000):
  0 failures, 2 trivial (n=1,2); no representation with smallest part > a(n).

Compute log: `logs/compute.log` (`DONE 200000 time 7666.7`).

## Limitations

- Extends data only; no new theorem.
- Minimality is checked computationally by exhaustive DFS per n, not by closed form.
- Witness-level checks cover all n; full minimality DFS re-run only at checkpoints.

## Novelty

New exact data for A401291 for n = 100001..200000 (100,000 new terms) with
witnesses and independent verification, extending the OEIS b-file (n<=10000)
and our previous package `erdos/1110` (n<=100000).
