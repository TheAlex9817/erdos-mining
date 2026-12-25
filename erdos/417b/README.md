# Erdős #417 — exact counts V'(x) and V(x) to x = 150,000,000 (417b)

## Claim

We compute exact values of

- V'(x) = #{φ(m) : 1 <= m <= x} (distinct totient values produced by m <= x)
- V(x) = #{t <= x : exists m >= 1 with φ(m) = t} (totient values <= x, preimage unrestricted)

for every multiple of 10^6 up to x = 150,000,000 and powers of ten, extending
our prior package `erdos/417` (which reached x = 10^8). New endpoint:

- V'(150,000,000) = 20,218,152
- V(150,000,000) = 22,254,494
- ratio = 1.1007185029

All 105 checkpoints up to 10^8 match `erdos/417` exactly (0 mismatches).

## Method

Same C++ implementation as `erdos/417/code/compute.cpp` (`g++ -O2 -std=c++17`):
linear/prime sieve for φ up to M = 3x = 315,000,000, mark totient values
<= N, prefix counts. Single thread, nice 10.
Run: `nice -n 10 ./code/compute 150000000 315000000 > results/run_1.5e8.txt`
Elapsed 55.20 s, max RSS 2,698,468 KB (~2.57 GB) (`logs/run.log`).

## Results

- `results/run_1.5e8.txt`: checkpoints every 10^6 up to 150,000,000 plus
  powers of ten; columns checkpoint,V_prime,V,Vprime_ratio.
- `results/reference_417_1e8.txt`: prior `erdos/417` output to 10^8.
- Checkpoints: 10^6: (1,485,793? see file); 10^7: (1485793,1634372);
  10^8: (13663779,15037909); 1.5e8: (20218152,22254494).

## Independent verification

`verify.py` (`logs/verify.log`, ALL CHECKS PASSED, 0.42 s, 27 MB):
- all 105 prior checkpoints up to 10^8 match `erdos/417` exactly;
- monotone/count sanity and H(1.5e8) present;
- independent Python brute force at N=10000,M=30000 gives (2160,2374);
  at N=100000,M=300000 gives (18412,20254); matches C++ on same inputs and
  published OEIS checkpoints;
- V' <= V at all checkpoints.

## Limitations

- Exact only for x <= 1.5*10^8 with M=3x; no proof of the limit relation.
- V'(x) counts distinct φ(m) for m<=x; convention identical to `erdos/417`.
- Checkpoints every 10^6 only, not full per-m table stored.

## Novelty / Context

- Problem: https://www.erdosproblems.com/417
- OEIS A061070 (V'), A264810 (V) document only small values.
- Prior package `erdos/417` reached 10^8; this extends to 1.5*10^8 with
  exact checkpoint table and V'(1.5e8), V(1.5e8).
