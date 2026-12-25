# Erdős #445 — computational verification (extension to 2,000,000)

## Claim

For every prime p ≤ 2,000,000, every block of L(p) consecutive integers contains
integers a, b (not necessarily distinct) with a b ≡ 1 (mod p), where L(p) is the
minimal such block length. Equivalently, the longest cyclic run of residues
mod p containing no complete inverse pair {r, r^{-1}} has length L(p)-1.

For all primes p ≤ 2,000,000, L(p) ≤ p^{3/4} (in fact
L(p)/p^{3/4} ≤ 0.9470557123…, attained at p = 47). The largest L(p) in range is
L(1358741) = 8979 (start residue 674882). No counterexample to the p^{3/4}
threshold was found.

## Exact convention

- Interval in the problem: open real interval (n, n + p^c). For integer blocks we
  use the minimal number L of consecutive integers guaranteeing an inverse pair.
- a, b need not be distinct (self-inverse residues 1 and p-1 count).
- Residues are taken in {0,…,p-1}; 0 is never part of an inverse pair.

## Method

For each prime p:
1. Compute r^{-1} mod p for r = 1,…,p-1 (linear-time recurrence).
2. Scan duplicated residue positions 0…2p-1, maintaining K = maximum over
   complete inverse pairs fully seen of their left endpoint. A position i with
   no pair ending at or before it gives an empty run of length i-K.
3. L(p) = (maximum empty run length) + 1. O(p) per prime.

Implemented in C++ (`code/scan.cpp`), compiled with -O2 -fopenmp, run with 2
threads, nice 10 (same code as `erdos/445b`).
`nice -n 10 ./code/scan 2000000 2 > results/scan_2000000.csv`
Elapsed 2999.25 s wall (50 min), max RSS 75,860 KB (`logs/scan_2000000.err`).

Independent Python verifier (`code/verify.py`) uses O(p^2) brute force for
p ≤ 200 and an independent O(p) recompute for a sampled set.

## Exact results (p ≤ 2,000,000, 148,932 primes)

- Maximum L(p): 8979 at p = 1,358,741 (start residue 674882).
- Maximum ratio L(p)/p^{3/4}: 0.9470557123 at p = 47 (L=17).
- All ratios ≤ 1; no ratio exceeds 1 (0 violations).
- Checkpoints: p=97 → L=28; p=997 → L=101; p=9973 → L=308;
  p=99991 → L=1278.
- Ranges:
  - p ≤ 100,000: 9591 primes, max L = 2171 at p = 87977.
  - p ≤ 200,000: 17983 primes, max L = 2625 at p = 197599.
  - p ≤ 1,000,000: 78497 primes, max L = 6303 at p = 899209.
  - p ≤ 2,000,000: 148932 primes, max L = 8979 at p = 1358741.
- New range (1,000,000, 2,000,000]: 70,435 new primes; smallest L there is
  3219; largest is 8979 at p = 1358741.
- Top L values: 1358741→8979, 1833157→8907, 1732961→8887, 1631177→8869,
  1928539→8839, 1699457→8637, 1873441→8625, 1882861→8333, 1987201→8333,
  1643827→8289.

Full table: `results/scan_2000000.csv` (148,932 rows + header, 7.1 MB),
`results/summary.json`.

## Independent verification

`code/verify.py` (`logs/verify.log`, ALL CHECKS PASSED, 16.65 s, 129 MB):
- prefix p ≤ 1,000,000 verified against the prior package `erdos/445b`
  (`results/reference_445b_1000000.csv.gz`): 78,497 primes, 0 mismatches;
- O(p^2) brute force for all 45 primes p ≤ 200: 0 mismatches;
- independent O(p) recompute for sampled primes (p=47, p=1358741, max-ratio p,
  first five primes > 1,000,000, and 15 random primes ≤ 20,000): 0 mismatches;
- ratio violations: 0.

## Documented frontier (checked 2026-12-25)

- https://www.erdosproblems.com/445 — status open; Heath-Brown [He00] proves
  c > 3/4.
- https://erdosproblems.ai/wiki/problems/diophantine_problems/E0445 — open for
  1/2 < c ≤ 3/4.
- https://mathoverflow.net/questions/69509/small-residue-classes-with-small-reciprocal
- https://github.com/google-deepmind/formal-conjectures (ErdosProblems/445.lean)
- Prior packages: `erdos/445` (p ≤ 200,000), `erdos/445b` (p ≤ 1,000,000).
- No published finite verification table beyond 2×10^5 was found.

## Novelty statement

Our contribution: an exact census of L(p) for all primes up to 2,000,000
(148,932 primes, 70,435 beyond the 445b frontier), with worst-case witnesses
and independent verification. Finite computational evidence consistent with
the p^{3/4} bound; it does not prove the asymptotic statement. No
counterexample found.

## Reproduction

```sh
g++ -O2 -std=c++17 -fopenmp code/scan.cpp -o code/scan
nice -n 10 ./code/scan 2000000 2 > results/scan_2000000.csv 2> logs/scan_2000000.err
python3 code/verify.py
python3 code/summarize.py results/scan_2000000.csv
```

## Limitations

- Finite range only; no asymptotic proof.
- Two-thread scan; 50 min wall time observed on a loaded shared host.
- The problem's open real interval of length p^c is approximated by an integer
  block of L consecutive integers; boundary effects are O(1).
- Self-inverse residues 1 and p-1 are counted as valid inverse pairs; a variant
  requiring a != b is not computed and would give larger L(p).
