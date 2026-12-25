# Erdős #325 — cumulative counts f_{k,3}(X) extended to 2·10^9 (325c)

## Claim (partial)

Exact cumulative counts

    f_{k,3}(X) = #{ n <= X : n = a^k + b^k + c^k, 0 <= a,b,c integers }

for k = 3, 4, 5 up to X = 2*10^9, extending our prior package `erdos/325b`
(X = 10^9) and the published OEIS b-files (k=3 ends near 8.5e4).

New exact values at X = 2*10^9:

| k | f_{k,3}(10^9) (matched 325b) | f_{k,3}(2·10^9) | new in (10^9, 2·10^9] |
|---:|---:|---:|---:|
| 3 | 100,735,176 | 201,100,244 | 100,365,068 |
| 4 | 771,754 | 1,294,479 | 522,725 |
| 5 | 38,945 | 58,512 | 19,567 |

All checkpoints up to 10^9 (powers of 10, 2e8, 5e8, 1e9) match `erdos/325b`
exactly. Counts include n = 0 as in the prior package convention.

## Exact definition / convention

Nonnegative kth powers, repetition and order allowed, zero allowed (a,b,c >= 0),
matching OEIS A004825 for k=3 and the convention documented in `erdos/325b`.

## Method

Same C++ enumeration as `erdos/325b/code/enumerate.cpp` (`-O2 -std=c++17`,
single thread, nice 10): enumerate unordered triples a<=b<=c with
a^k+b^k+c^k <= X, mark a bitset, count set bits and checkpoints. Added optional
sampling of set bits > X/2 (first 20, last 20, reservoir 20 with fixed seed
20261233) into `results/samples_k{k}_2e9.txt` for independent representation
checks; counting algorithm unchanged.

Run: `nice -n 10 ./code/enumerate k 2000000000 "" results/samples_k{k}_2e9.txt`
for k=3,4,5. Memory 2 GB bitset (vector<char> of length 2*10^9+1); k=3 ~? s,
k=4/k=5 seconds (`logs/run_k*.log`).

## Results

- `results/counts_k3_2e9.txt`, `counts_k4_2e9.txt`, `counts_k5_2e9.txt`:
  checkpoints X=1,10,...,10^9,2·10^9.
- `results/samples_k{3,4,5}_2e9.txt`: 60 new values per k.
- Reference checkpoints: `results/reference_325b_counts_k{3,4,5}.txt`.

## Independent verification

`verify.py` (`logs/verify.log`, ALL CHECKS PASSED, 2.81 s, 13 MB):
- every checkpoint in `erdos/325b` (12 checkpoints per k up to 10^9) matches
  `counts_k{k}_2e9.txt` exactly;
- counts are nondecreasing and X=2*10^9 present;
- for each k, `code/verify_sample_fast.py` checks all 60 sampled new values
  with an independent exact representation search (kth-power set lookup):
  0 failures;
- independent small-prefix implementation `code/verify_independent.py`
  reproduces k=3 X=100000 count = 11663.

## Limitations

- Exact enumeration counts distinct representable sums only; no proof of
  conjectured density/asymptotics.
- Only checkpoints/power values stored, not full membership list (2 GB bitset).
- Verification of new range uses prefix checks plus 60 sampled representations
  per k, not a second full 2e9 enumeration.

## Novelty / Context

- OEIS A004825 (k=3): b-file 10000 terms ending 85401; no published cumulative
  count at 10^9/2·10^9 found.
- Erdős #325: https://www.erdosproblems.com/325
- Prior packages: `erdos/325` (to 10^7), `erdos/325b` (to 10^9).
- This package adds exact f_{k,3}(2*10^9) for k=3,4,5 with checkpoints and
  sample verification.
