# Erdős Problem #412 — component count of the iterated sigma functional graph (OEIS A216200) to 3·10⁸

## Claim

New exact values of OEIS A216200 (number of disjoint trees under iteration of
sigma up to n), extending our prior package `erdos/412b` (2·10⁸) to 3·10⁸:

- a(250,000,000) = 81,814,638 (new)
- a(300,000,000) = 98,175,337 (new)
- All prior checkpoints reproduced exactly: a(200,000)=65,447,
  a(10^6)=327,165, a(10^7)=3,272,134, a(5·10^7)=16,362,003,
  a(10^8)=32,725,117, a(1.5·10^8)=49,086,952, a(2·10^8)=65,451,044.

## Source / definition

- OEIS A216200: "Number of disjoint trees that appear while iterating the sum
  of divisors function up to n." OFFSET 1,2.
- a(1)=1 and for n>1, a(n) = a(n-1) + 1 - A054973(n), i.e. iterating n=1..N,
  c accumulates preimages sigma(x)=n and a(n)=n-c.
- Erdős problem #412: https://www.erdosproblems.com/412

## Frontier check

- https://oeis.org/A216200: published exact values only to a(10^7) = 3,272,134
  (Hasler, 2019); b-file n=1..10000.
- Prior package `erdos/412b`: exact to 2·10^8.
- No published exact value beyond 10^7 found on OEIS/comments (checked 2026-12-25).

## Method

Same C program as `erdos/412b/code/a216200.c` with milestones extended to
250,000,000 and 300,000,000:

1. Sieve sigma(n) for n ≤ N with uint32 array.
2. Build indegree array indeg[s] = #{x ≥ 2 : sigma(x) = s ≤ N}.
3. Single pass n=1..N: c += indeg[n]; a(n) = n - c.

Run: `nice -n 10 ./code/a216200 300000000 results/a_3e8.txt`
Elapsed 121.93 s, peak RSS 2,345,556 KB (~2.24 GB) (`logs/run_stderr.log`).
Overflow diagnostics: max_sigma=1,480,550,400 < 2^32; max_indeg=9,894.

## Independent verification

`code/verify.py` (`logs/verify.log`, ALL CHECKS PASSED):
- all 7 prior checkpoints from `erdos/412b` match exactly (0 mismatches);
- published OEIS checkpoints a(10^6)=327,165, a(10^7)=3,272,134 match;
- independent Python sigma sieve up to 200,000 reproduces published
  a(100)=33, a(1000)=333, a(10000)=3282, a(100000)=32739 and a(200000)=65447;
- new values a(250M)=81,814,638 and a(300M)=98,175,337 present and increasing;
- overflow and memory diagnostics within limits (<2^32, <4GB).

## Limitations

- Computational census only; no proof of asymptotics.
- Only milestone values stored for N=3·10⁸ (not the full a(n) table).
- Checkpoints at 200M..300M are 250M and 300M only.

## Novelty / Context

- https://oeis.org/A216200 (values only to 10^7)
- https://www.erdosproblems.com/412
- Prior `erdos/412b` to 2·10⁸.
- New exact values at 2.5·10⁸ and 3·10⁸.
