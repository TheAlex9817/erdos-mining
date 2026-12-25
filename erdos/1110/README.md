# Erdős problem #1110 / OEIS A401291 — computational extension

## Claim

Partial computational extension: exact values of A401291(n) for n = 1..100000,
with a witnessing antichain partition for every n and independent verification.
No change to the documented mathematical frontier is claimed beyond the data.

## Definition

A401291(n) is the maximum possible smallest part in a partition of n into
3-smooth numbers (numbers of the form 2^a 3^b, a,b >= 0) such that no part
divides another (pairwise divisibility-incomparable, an antichain). Equivalently,
a(n) = max m such that n can be written as a sum of 3-smooth numbers all >= m
with no one dividing another. A401291(n) = n iff n is 3-smooth (OEIS A003586).

## Documented frontier

- OEIS A401291: "Maximum possible smallest part in a partition of n into
  3-smooth numbers, no part dividing another." b-file: n = 1..10000.
  URLs: https://oeis.org/A401291 , https://oeis.org/A401291/b401291.txt
- Last documented terms (verified): a(9997)=1024, a(9998)=972, a(9999)=2187,
  a(10000)=1296.
- Erdős problem #1110: https://www.erdosproblems.com/1110
  (Erdős–Lewin; Erdős conjecture on sums of 2^k 3^l, none dividing another.)
- Related: A003586 (3-smooth numbers), A355915 (number of such partitions).
- Branicky program for A355915: https://oeis.org/A355915/a355915_1.py.txt

## Method

For each n we try candidate minimums m in decreasing order among 3-smooth
numbers <= n. For a fixed m, a depth-first search over 3-smooth parts p with
m < p <= n that are divisibility-incomparable with m and with every chosen part
checks whether some subset sums to n - m. The first feasible m (largest) is
a(n); the chosen subset plus m is the witness. Minimality follows because all
larger 3-smooth candidates were tried and failed.

Complexity: number of 3-smooth values up to 100000 is 101, so each search is
small; total runtime ~22 minutes on one thread at nice priority 10.

## Exact results

- Range: n = 1..100000.
- Checkpoints: a(10000)=1296, a(50000)=3456, a(100000)=6912.
- Full table: results/a_values.tsv
- Witnesses: results/witnesses.jsonl

## Independent verification

- Prefix n=1..10000 vs OEIS b-file: 10000 terms, 0 mismatches.
- All 100000 witnesses validated (3-smooth parts, pairwise incomparable,
  sum = n, minimum = a(n)): 0 bad.
- Minimality rechecked at 20 checkpoints (n = 5000, 10000, ..., 100000):
  no representation with smallest part strictly greater than a(n): 0 failures.
- Logs: logs/compute.log, logs/independent_verify.log.

## Reproduction

    python3 code/compute_a401291.py 100000 results/a.tsv results/w.jsonl
    python3 independent_verification/verify.py

Compute should run with `nice -n 10`, at most 2 threads, under 4 GB RAM.

## Limitations

- Extends data only; no proof of new theorems.
- Minimality verified computationally (exhaustive DFS per n), not by closed form.
- Range limited to n <= 100000 by a ~22-minute single-thread run.

## Novelty statement

New exact data for A401291 from n=10001 to 100000 (90000 new terms) with
witnesses and independent verification, extending the OEIS b-file (n<=10000).
