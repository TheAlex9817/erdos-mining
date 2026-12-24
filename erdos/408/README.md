# Erdős #408 — iterated Euler totient depth f(n)

## Claim

For `f(n) = min{k >= 1 : phi_k(n) = 1}` (OEIS A049108, offset 1; `a(1)=1`, `a(n)=a(phi(n))+1` for n>=2), we provide an exact census up to `X = 10^9`:

- maximum `f(n)` for `n <= 10^9` is **31**, first attained at `n = 541073537`, last at `n = 999980893`;
- histogram (counts `#{n <= 10^9 : f(n)=k}`) for k=1..31 (see `results/histogram_1000000000.tsv`);
- mean `25.4975221990`, variance `2.5869811245`;
- checkpoints at every power of ten from 10 to 10^9.

This extends the documented OEIS b-file (n=1..10000) by five orders of magnitude and is, to our knowledge, the first published exact distribution to 10^9.

## Definition and convention

`phi_1(n)=phi(n)`, `phi_k(n)=phi(phi_{k-1}(n))`. `f(n)=min{k: phi_k(n)=1}`. Since `phi(1)=1`, `f(1)=1`. OEIS A049108 equals A003434 + 1. Verified against the b-file for n=1..10000 with 0 mismatches.

## Method

Linear/segmented sieve for Euler totient up to X, then DP `f[n]=f[phi[n]]+1` in increasing n (valid because `phi[n]<n`). Segmented version keeps only a block of phi values in memory, allowing X=10^9 within ~1 GB (f array of uint8). Compiled with g++ -O3, single thread, `nice -n 10`.

Complexity: ~O(X log log X) time, O(X) bytes (f array). Runtime ~2 min for 10^9.

## Reproduction

```bash
cd erdos/408
g++ -O3 -std=c++17 -o code/compute_seg code/compute_seg.cpp
nice -n 10 ./code/compute_seg 1000000000 verify/b049108.txt
```

Outputs in `results/`: `summary_*.txt`, `histogram_*.tsv`, `checkpoints_*.tsv`, `hist_*_*.tsv`.

## Independent verification

1. Full comparison against OEIS b-file `verify/b049108.txt` (n=1..10000): 0 mismatches (logged).
2. Independent segmented-vs-direct comparison for n=1..200000: phi computed by trial division, f by direct iteration; 0 mismatches (`verify/verify_direct`).
3. Direct iteration spot checks: f(541073537)=31, f(999980893)=31, f(10^9)=28, matching the sieve.
4. Segmented implementation cross-checked against the linear-sieve implementation for 10^7: identical summary and histogram.

## Novelty / Context

Documented frontier before this work: OEIS A049108 b-file by Reinhard Zumkeller, n=1..10000 (`https://oeis.org/A049108/b049108.txt`). OEIS comments/links: Pillai (log_3 n << f(n) << log_2 n), Shapiro multiplicativity, Erdős–Granville–Pomerance–Spiro (distribution conditional on Elliott–Halberstam). Erdős problem page #408 (`https://www.erdosproblems.com/408`). No published exact distribution beyond 10^4 was found in these sources. Our census to 10^9 provides new exact counts, max, and records.

Sources:
- https://www.erdosproblems.com/408
- https://oeis.org/A049108
- https://oeis.org/A049108/b049108.txt
- Pillai (1929), Shapiro (1950), Erdős–Granville–Pomerance–Spiro (1990).

## Limitations

- Exact census only, no proof of asymptotic distribution.
- Memory ~1 GB for X=10^9; larger X requires segmented/block approach with larger f storage.
- No full per-n list stored (only aggregates) to keep package small.
- Variance computed as population variance over 1..X.
EOF
echo done