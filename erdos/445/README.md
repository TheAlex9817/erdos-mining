# Erdős #445 — computational verification

## Claim

For every prime p ≤ 100000, every block of L(p) consecutive integers contains
integers a, b (not necessarily distinct) with a b ≡ 1 (mod p), where L(p) is the
minimal such block length.  Equivalently, the longest cyclic run of residues
mod p containing no complete inverse pair {r, r^{-1}} has length L(p)-1.

For all primes p ≤ 100000, L(p) ≤ p^{3/4} (in fact L(p)/p^{3/4} ≤ 0.94706…,
attained at p = 47).  The largest L(p) in range is L(87977) = 2171.  No
counterexample to the p^{3/4} threshold was found.

## Exact convention

- Interval in the problem: open real interval (n, n + p^c).  For integer blocks we
  use the minimal number L of consecutive integers guaranteeing an inverse pair.
- a, b need not be distinct (self-inverse residues 1 and p-1 count).
- Residues are taken in {0,…,p-1}; 0 is never part of an inverse pair.

## Method

For each prime p:
1. Compute r^{-1} mod p for r = 1,…,p-1.
2. Scan duplicated residue positions 0…2p-1, maintaining K = maximum over
   complete inverse pairs fully seen of their left endpoint.  A position i with
   no pair ending at or before it gives an empty run of length i-K.
3. L(p) = (maximum empty run length) + 1.  O(p) per prime.

Implemented in C++ (`code/scan.cpp`), compiled with -O2.

## Exact results (p ≤ 100000, 9591 primes)

- Maximum L(p): 2171 at p = 87977 (start residue 42904).
- Maximum ratio L(p)/p^{3/4}: 0.9470557123 at p = 47 (L=17).
- All ratios ≤ 1; no ratio exceeds 1.
- Checkpoints: p=97 → L=28; p=997 → L=101; p=9973 → L=308;
  p=99991 → L=1278.

Extended run to p ≤ 200000 (17983 primes) also found no ratio > 1;
maximum L = 2625 at p = 197599.

## Independent verification

- `verify.py` recomputes L(p) by O(p^2) brute force for all p ≤ 200 and checks
  agreement with the scan (0 mismatches).
- The worst case p = 47, interval residues 16,…,31 (length 16) is verified to
  contain no inverse pair; every 17 consecutive residues contains one.

## Novelty / Context

Known results: Heilbronn (unpublished) for c close to 1; Heath-Brown [He00]
via Kloosterman sums for all c > 3/4.  The MathOverflow discussion
(https://mathoverflow.net/questions/69509/small-residue-classes-with-small-reciprocal)
and the erdosproblems page (https://www.erdosproblems.com/445) document the
p^{3/4} bound but no finite verification table.  MathMining has no submission
#445 as of 2026-12-24 (checked MathMining snapshot of 2026-12-24).

Our contribution: an exact census of L(p) for all primes up to 100000 (and
200000), with worst-case witnesses and independent verification.  This is
finite computational evidence consistent with the p^{3/4} bound; it does not
prove the asymptotic statement.

## Reproduction

```sh
g++ -O2 -std=c++17 code/scan.cpp -o code/scan
nice -n 10 ./code/scan 100000 > results/scan_100000.csv
python3 verify.py
```

## Limitations

- Finite range only; no asymptotic proof.
- Single-threaded scan; p up to 100000 takes a few seconds, 200000 ~113 s.
- The problem's open real interval of length p^c is approximated by an integer block of L consecutive integers; boundary effects are O(1).
- Self-inverse residues 1 and p-1 are counted as valid inverse pairs; a variant requiring a != b is not computed and would give larger L(p).

