# Erdős #976 — computational extension: greatest prime divisor of product_{m<=N} (m^2+1)

## Claim

We extend the exact table of

    F(N) = F_{x^2+1}(N) = greatest prime divisor of prod_{1<=m<=N} (m^2+1)

to N = 10,000,000, with checkpoints F(10^k) for k=1..7 and the full exact
list of record-breaking pairs (m, p) (456,363 records). Claim level: partial
(computational data only; no asymptotic proof).

## Definition (verified against source)

F_f(n) is the greatest prime divisor of prod_{1<=m<=n} f(m). For f(x)=x^2+1
this is the running maximum of the largest prime factor of m^2+1.
Source: https://www.erdosproblems.com/976

## Documented frontier and sources

- Problem page: https://www.erdosproblems.com/976
- Forum discussion: https://www.erdosproblems.com/forum/discuss/976 (comments by Przemek Chojecki;
  bounds: Hooley 1967 P(n^2+1) >= n^{11/10}, Merikoski 2019 >= n^{1.279}, Carella 2025 >= x^{3/2})
- OEIS A219586 "Greatest prime factor of Product_{x=1..n}(x^2+1)":
  https://oeis.org/A219586 (published table to n=10000, Vincenzo Librandi)
- OEIS A014442 "Largest prime factor of n^2+1": https://oeis.org/A014442
  (published table to n=10000, T. D. Noe)
- MathOverflow: https://mathoverflow.net/questions/337291
- Carella, "Largest Prime Factors of Quadratic Polynomials", arXiv:2308.10075

Fresh check on 2026-12-25/26: OEIS A219586 and A014442 still provide tables only to
n=10000; no published exact record table beyond n=10^6 was found. The 2026 forum
comment (Aron Bhalla) discusses conditional n^d under strong prime-values hypotheses.

## Exact results

Checkpoints:

| N        | F(N)            |
|----------|-----------------|
| 10       | 101             |
| 100      | 8837            |
| 1000     | 972197          |
| 10000    | 99800101        |
| 100000   | 9999200017      |
| 1000000  | 999920001601    |
| 10000000 | 99999200001601  |

Full record list: results/records.csv (456363 records, columns m,prime).
Checkpoint values: results/F_values.txt.

## Method

1. Allocate val[m]=m^2+1 (uint64) for m=1..N.
2. Sieve primes p <= N.
3. p=2: divide val[m] for odd m.
4. For each prime p ≡ 1 (mod 4): compute r with r^2 ≡ -1 (mod p); divide val[m] by p
   for m in the two residue classes r, p-r mod p.
   Primes p ≡ 3 (mod 4) never divide m^2+1, skipped.
5. After all primes <= N, any remaining val[m]>1 is a single prime > N, because
   m^2+1 <= N^2+1 and two factors > N would exceed it (verified by deterministic
   Miller-Rabin for <2^64).
6. Track per-m largest prime factor; running maximum gives F(N) and records.

Complexity ~ O(N log log N); memory ~ 160 MB for N=10^7. Runs in under 1 minute.

## Independent verification

- Prefix N=1..10^6 records and checkpoints match the previous package exactly
  (0 mismatches, 54111 records).
- code/verify_indep.cpp: deterministic Miller-Rabin for <2^64 for every record prime
  (456363 primes), divisibility p | m^2+1, running-max monotonicity, checkpoints.
- Independently factored every 100th record (4564 numbers) and 9000 sampled positions
  in [10^6+1, 10^7] using Pollard rho; 0 mismatches; no sampled largest prime factor
  exceeds the recorded running maximum.
- All 456363 record primes pass deterministic Miller-Rabin.

## Limitations

- Single polynomial x^2+1 only; general f not addressed.
- Exact arithmetic data; no asymptotic proof.
- Computation single-threaded; N=10^7 took <1 min.
- No claim about open conjecture F >> n^{1+c}; data consistent with n^2 scaling
  at this range.

## Reproduction

    g++ -O2 -std=c++17 -o code/compute code/compute.cpp
    cd results && ../code/compute 10000000
    g++ -O2 -std=c++17 -o code/verify_indep code/verify_indep.cpp
    cd results && ../code/verify_indep 10000000 records.csv

## Files

- code/compute.cpp — main computation
- code/verify_indep.cpp — independent verification
- results/F_values.txt, results/records.csv
- logs/run.log
- manifest.sha256