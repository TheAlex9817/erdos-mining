# Erdős #976 — computational extension to N = 100,000,000 (976d)

## Claim

We extend the exact table of

    F(N) = F_{x^2+1}(N) = greatest prime divisor of prod_{1<=m<=N} (m^2+1)

from our prior packages `erdos/976b` (N = 10,000,000) and `erdos/976c`
(N = 50,000,000) to **N = 100,000,000**, with checkpoints F(10^k) and the full
exact list of record-breaking pairs (m, p): **3,954,182 records**
(1,894,614 new beyond 50,000,000).
Claim level: partial (computational data only; no asymptotic proof).

## Definition

F_f(n) is the greatest prime divisor of prod_{1<=m<=n} f(m). For f(x)=x^2+1
this is the running maximum of the largest prime factor of m^2+1.
Source: https://www.erdosproblems.com/976

## Documented frontier and sources

- Problem page: https://www.erdosproblems.com/976
- OEIS A219586: https://oeis.org/A219586 (published table to n=10000)
- OEIS A014442: https://oeis.org/A014442 (published table to n=10000)
- Prior packages: `erdos/976` (N=10^6), `erdos/976b` (N=10^7),
  `erdos/976c` (N=5*10^7).
- Fresh check 2026-12-25: no published exact record table beyond n=10^6 was
  found; our package extends to 10^8.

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
| 100,000,000 | 9,999,993,200,001,157 |

- `results/records.csv.gz`: 3,954,182 records (m,prime), columns `m,prime`
  (gzip of 100,254,976-byte CSV).
- Last record: m = 99,999,966, p = 9,999,993,200,001,157.
- New records beyond 50,000,000: 1,894,614.

## Method

Same algorithm as `erdos/976c/code/compute.cpp`:
1. Allocate val[m]=m^2+1 (uint64) for m=1..N.
2. Sieve primes p <= N.
3. Divide out p=2 on odd m; for primes p ≡ 1 (mod 4), compute r with
   r^2 ≡ -1 (mod p) and divide val[m] by p in both residue classes.
4. Remaining val[m] > 1 is a single prime > N (verified by deterministic
   Miller-Rabin for <2^64).
5. Running maximum gives F(N) and the record list.

Run: `nice -n 10 ./code/compute 100000000` from `/tmp/opencode/976d`.
Elapsed 333.22 s, max RSS 1,686,536 KB (`logs/compute_stderr.log`).

## Verification

- Prefix records m <= 50,000,000 are byte-identical to `erdos/976c`
  `results/records.csv`: 2,059,568 records, 0 mismatches
  (`logs/prefix_976c.log`).
- `code/verify_indep 100000000 records.csv` (`logs/verify.log`):
  - all 3,954,182 record primes pass deterministic Miller-Rabin, divide
    m^2+1, and form a strict running maximum: 0 mismatches;
  - all 8 checkpoints at 10^k recomputed from the record list;
  - 5,006 sampled records independently factored (Pollard rho): 0 mismatches;
  - 10,000 sampled positions in [1,000,001, 10^8] recomputed: 0 mismatches.
  - `VERIFY_DONE basic_mismatches=0 sample_record_mismatches=0 sample_pos_mismatches=0`.

## Limitations

- Computational data only; no asymptotic proof.
- Single polynomial x^2+1; no other polynomials checked.
- Full new range computed by one C++ implementation; independent checks are
  prefix (byte-identical to 976c) plus exhaustive record validation and
  sampling.

## Files

- `code/compute.cpp`, `code/verify_indep.cpp`
- `results/F_values.txt`, `results/records.csv.gz`
- `results/reference_976c_F_50m.txt`,
  `results/reference_976c_records_50m.csv.gz`
- `logs/` (compute, prefix, verify, commands)
- `README.md`, `body.txt`, `manifest.sha256`

## Novelty

Extends the exact record table of largest prime factors of m^2+1 from
N = 5*10^7 (our 976c) to N = 10^8, adding 1,894,614 new records, last at
m = 99,999,966 with p = 9,999,993,200,001,157.
