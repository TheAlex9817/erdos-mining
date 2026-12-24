# Erdős Problem #710 — Extended Exact Values of A390246

## Claim

We extend the documented OEIS sequence A390246 (`a(n)`) from `n = 10000` to `n = 20000`.  
For every `n` in `10001..20000`, `results/a_10001_20000.txt` gives the exact value `a(n)`.

The documented frontier is `a(10000) = 20626`; the new endpoint is `a(20000) = 42561`.

## Definition

`a(n)` is the least integer `k` such that there exist `n` distinct integers `b_1, ..., b_n` with

```
n < b_i < n + k
```

and `i | b_i` for `1 <= i <= n`.

Equivalently, in the interval `(n, n+k)` there is a perfect matching between each `i` and a distinct multiple of `i`. This is the same sequence as OEIS A390246 (offset `1,1`). The related OEIS sequence A219787 uses the closed interval `[n+1, A219787(n)]`; the two are related by

```
a(n) = A219787(n) - (n-1).
```

## Method

We model the problem as bipartite matching:

- left vertices: `i = 1, ..., n`
- right vertices: integers `v = n+1, n+2, ...`
- edge `i -- v` iff `i | v`

For each `n`, we increase `v` from `n+1` upward, adding all edges whose right endpoint is `v`, and maintain a maximum matching. The first `v` at which the matching has size `n` gives

```
a(n) = v - n + 1.
```

The implementation is `code/compute.cpp`, a C++ port and optimization of the Python program linked from OEIS A390246. It uses a heap of next multiples and augmenting-path matching.

## Verification

1. Positive control against the documented b-file (`results/b390246.txt`):
   - Verified `n = 1..500` in full, a random sample of 40 values in `1..10000`, and `n = 9998..10000`: 0 mismatches.
   - Last documented term: `a(10000) = 20626`.

2. Minimality on new values:
   - `code/verify` is an independent checker for a fixed upper bound `R = n + k - 1`.
   - For `50` sampled `n` in `10001..20000`, including endpoints and `n = 19998`, both:
     - `R = n + a(n) - 1` finds a perfect matching (`FOUND`);
     - `R = n + a(n) - 2` does not (`NOTFOUND`, matching size `n-1`).
   - Log: `logs/verify_samples.tsv`.

3. Explicit matchings:
   - `logs/matching_n10001.txt` and `logs/matching_n20000.txt` contain one `right_vertex left_vertex` pair per matched `i`.
   - Each has exactly `n` pairs, and every pair satisfies divisibility.

4. Conjecture check:
   - For `n = 1..500`, where A219787 data is available, `a(n) = A219787(n) - (n-1)` holds with `0` mismatches.

## Results

- New terms: `10000` values for `n = 10001..20000`.
- File: `results/a_10001_20000.txt`
- First new values: `a(10001) = 20625`, `a(10002) = 20624`, `a(10003) = 20623`.
- Last values: `a(19998) = 42503`, `a(19999) = 42502`, `a(20000) = 42561`.

## Novelty / Context

The OEIS b-file for A390246 documents `10000` terms, ending at `a(10000) = 20626`:
- OEIS A390246: https://oeis.org/A390246
- b-file: https://oeis.org/A390246/b390246.txt
- Problem statement: https://www.erdosproblems.com/710

This package provides exact values for `n = 10001..20000`, beyond the documented b-file frontier. The related sequence A219787 is documented to `n = 500`:
- OEIS A219787: https://oeis.org/A219787

The conjectured identity `a(n) = A219787(n) - (n-1)` was checked on the documented overlap `n = 1..500` with no mismatches.

## Reproduction

```sh
cd erdos/710
g++ -O2 -std=c++17 code/compute.cpp -o code/compute
nice -n 10 code/compute 10001 20000 results/out.txt
```

Independent check for one value:

```sh
g++ -O2 -std=c++17 code/verify.cpp -o code/verify
code/verify 10001 30625 logs/matching_n10001.txt
```

## Limitations

- Each `a(n)` is computed independently by matching; this is computational evidence, not a proof of the general asymptotic asked by Erdős and Pomerance.
- The conjecture `a(n) = A219787(n) - (n-1)` is verified only where A219787 data is available (`n <= 500`), not over the newly computed range.
- Minimality was independently checked on a sample of `50` new values, not all `10000`.
