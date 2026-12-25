# Erdős #976 — computational extension to N = 50,000,000 (976c)

## Claim

We extend the exact table of

    F(N) = F_{x^2+1}(N) = greatest prime divisor of prod_{1<=m<=N} (m^2+1)

from our prior package `erdos/976b` (N = 10,000,000) to **N = 50,000,000**,
with checkpoints F(10^k), k=1..7, F(50,000,000) and the full exact list of
record-breaking pairs (m, p): **2,059,568 records** (1,603,205 new beyond 10^7).
Claim level: partial (computational data only; no asymptotic proof).

## Definition

F_f(n) is the greatest prime divisor of prod_{1<=m<=n} f(m). For f(x)=x^2+1
this is the running maximum of the largest prime factor of m^2+1.
Source: https://www.erdosproblems.com/976

## Documented frontier and sources

- Problem page: https://www.erdosproblems.com/976
- OEIS A219586: https://oeis.org/A219586 (published table to n=10000)
- OEIS A014442: https://oeis.org/A014442 (published table to n=10000)
- Prior packages: `erdos/976` (N=10^6), `erdos/976b` (N=10^7).
- Fresh check 2026-12-25: no published exact record table beyond n=10^6 was
  found; our package extends to 5*10^7.

## Exact results

Checkpoints (`results/F_values.txt`):

| N | F(N) |
|---:|---:|
| 10 | 101 |
| 100 | 8,837 |
| 1,000 | 972,197 |
| 10,000 | 99,800,101 |
| 100,000 | 9,999,200,017 |
| 1,000,000 | 999,920,001,601 |
| 10,000,000 | 99,999,200,001,601 |
| 50,000,000 | 2,499,996,600,001,157 |

- `results/records.csv`: 2,059,568 records (m,prime), columns `m,prime`.
- Last record: m = 49,999,966, p = 2,499,996,600,001,157.
- New records beyond 10^7: 1,603,205.

## Method

Same algorithm as `erdos/976b/code/compute.cpp`:
1. Allocate val[m]=m^2+1 (uint64) for m=1..N.
2. Sieve primes p <= N.
3. Divide out p=2 on odd m; for primes p ≡ 1 (mod 4), compute r with
   r^2 ≡ -1 (mod p) and divide val[m] by p in both residue classes.
4. Remaining val[m] > 1 is a single prime > N (verified by deterministic
   Miller-Rabin for <2^64).
5. Running maximum gives F(N) and the record list.

Run: `nice -n 10 ../code/compute 50000000` from `results/`
Elapsed 134.65 s, max RSS 845,616 KB (826 MB) (`logs/run_stderr.log`).

## Independent verification

- Prefix N = 1..10^7: filtered records (456,363 records plus header) are
  byte-identical to `erdos/976b/results/records.csv` (0 mismatches,
  `logs/prefix_check.txt`).
- `code/verify_indep.cpp` independent checker (`logs/verify.log`,
  VERIFY_DONE with 0 mismatches):
  - all 2,059,568 record primes pass deterministic Miller-Rabin, divide
    m^2+1, and form a strictly increasing running maximum;
  - all checkpoints at 10^k and 50,000,000 match;
  - 5,012 sampled records independently factored with Pollard rho: 0 mismatches;
  - 10,000 sampled positions in [1,000,001, 50,000,000] independently factored:
    0 positions where the largest prime factor exceeds the recorded F.

## Limitations

- Single polynomial x^2+1 only; general f not addressed.
- Computational data only; no asymptotic proof.
- Checkpoints beyond 10^7 are at 50,000,000 only.

## Novelty / Context

- https://www.erdosproblems.com/976
- https://oeis.org/A219586, https://oeis.org/A014442
- Prior `erdos/976b` (N=10^7, 456,363 records).
- New: exact F(N) and complete record list to N=50,000,000; 1,603,205 new
  records; F(50,000,000) = 2,499,996,600,001,157.
