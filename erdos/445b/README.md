# Erdős #445 — computational verification (extension to 1,000,000)

## Claim

For every prime p ≤ 1,000,000, every block of L(p) consecutive integers contains
integers a, b (not necessarily distinct) with a b ≡ 1 (mod p), where L(p) is the
minimal such block length.  Equivalently, the longest cyclic run of residues
mod p containing no complete inverse pair {r, r^{-1}} has length L(p)-1.

For all primes p ≤ 1,000,000, L(p) ≤ p^{3/4} (in fact L(p)/p^{3/4} ≤ 0.9470557123…,
attained at p = 47).  The largest L(p) in range is L(899209) = 6303.  No
counterexample to the p^{3/4} threshold was found.

## Exact convention

- Interval in the problem: open real interval (n, n + p^c).  For integer blocks we
  use the minimal number L of consecutive integers guaranteeing an inverse pair.
- a, b need not be distinct (self-inverse residues 1 and p-1 count).
- Residues are taken in {0,…,p-1}; 0 is never part of an inverse pair.

## Method

For each prime p:
1. Compute r^{-1} mod p for r = 1,…,p-1 (linear-time recurrence).
2. Scan duplicated residue positions 0…2p-1, maintaining K = maximum over
   complete inverse pairs fully seen of their left endpoint.  A position i with
   no pair ending at or before it gives an empty run of length i-K.
3. L(p) = (maximum empty run length) + 1.  O(p) per prime.

Implemented in C++ (`code/scan.cpp`), compiled with -O2 -fopenmp, run with 2
threads.  Independent Python verifier (`code/verify.py`) uses O(p^2) brute force
for p ≤ 200 and an independent O(p) recompute for a sampled set.

## Exact results (p ≤ 1,000,000, 78497 primes)

- Maximum L(p): 6303 at p = 899209 (start residue 2).
- Maximum ratio L(p)/p^{3/4}: 0.9470557123 at p = 47 (L=17).
- All ratios ≤ 1; no ratio exceeds 1 (0 violations).
- Checkpoints: p=97 → L=28; p=997 → L=101; p=9973 → L=308;
  p=99991 → L=1278.
- Ranges:
  - p ≤ 100,000: 9591 primes, max L = 2171 at p = 87977.
  - p ≤ 200,000: 17983 primes, max L = 2625 at p = 197599.
  - p ≤ 1,000,000: 78497 primes, max L = 6303 at p = 899209.

Full table: `results/scan_1000000.csv` (and `.csv.gz`).

## Independent verification

- `code/verify.py` recomputes L(p) by O(p^2) brute force for all p ≤ 200 and
  checks agreement with the scan (0 mismatches).
- Prefix p ≤ 200,000 verified against the prior package 445: 0 mismatches over
  17983 primes.
- Sample of 22 primes spread across the range (including p=47, max-L p=899209,
  worst-ratio p=47, first primes beyond 200,000, and random spread) verified with
  an independent implementation (0 mismatches).
- Worst case p = 47, interval residues 16,…,31 (length 16) contains no inverse pair;
  every 17 consecutive residues contains one.

## Documented frontier (checked 2026-12-25/26)

- https://www.erdosproblems.com/445 — status open; Heath-Brown [He00] proves c > 3/4;
  Heilbronn (unpublished) for c sufficiently close to 1. Page last edited 2025-12-27.
- https://erdosproblems.ai/wiki/problems/diophantine_problems/E0445 — open for
  1/2 < c ≤ 3/4.
- https://mathoverflow.net/questions/69509/small-residue-classes-with-small-reciprocal —
  discussion; p^{3/4} bound, open improvement.
- https://github.com/google-deepmind/formal-conjectures (ErdosProblems/445.lean) —
  formal statement, research open.
- https://github.com/DTitovAI/erdos-445-logarithmic-windows — preprint (2026-12-20)
  on logarithmic improvement for density-one set of primes; not a full census.
- No published finite verification table beyond 2×10^5 was found. MathMining had no
  submission #445 as of 2026-12-24 (per prior package).

## Novelty statement

Our contribution: an exact census of L(p) for all primes up to 1,000,000 (78,497
primes), with worst-case witnesses and independent verification, extending the prior
exact census (up to 200,000).  Finite computational evidence consistent with the
p^{3/4} bound; it does not prove the asymptotic statement.  No counterexample found.

## Reproduction

```sh
g++ -O2 -std=c++17 -fopenmp code/scan.cpp -o code/scan
nice -n 10 ./code/scan 1000000 2 > results/scan_1000000.csv 2> logs/scan_1000000.err
python3 code/verify.py results/scan_1000000.csv
python3 code/summarize.py results/scan_1000000.csv
```

## Limitations

- Finite range only; no asymptotic proof.
- Two-thread scan; ~5 min wall time observed.
- The problem's open real interval of length p^c is approximated by an integer block of L
  consecutive integers; boundary effects are O(1).
- Self-inverse residues 1 and p-1 are counted as valid inverse pairs; a variant
  requiring a != b is not computed and would give larger L(p).

## Logs

- `logs/scan_1000000.err`
