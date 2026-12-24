# Erdős #976 — computational results for f(x)=x²+1

## Claim

We compute exact values of

    F_{x^2+1}(N) = max prime divisor of ∏_{m=1}^N (m²+1)

for N up to 10^6, with checkpoints at N = 10^k (k=1..6) and the full list of
record-breaking pairs (m, p) where a new largest prime factor first appears.

Definition (verified against https://www.erdosproblems.com/976):
F_f(n) is the greatest prime divisor of ∏_{1≤m≤n} f(m). For f(x)=x²+1 this is
the running maximum of the largest prime factor of m²+1.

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

Full record list: `results/records.csv` (54111 records, columns m,prime).
Checkpoint values: `results/F_values.txt`.

Growth: F(10^6) ≈ 10^12 = (10^6)^2, i.e. ~ N², consistent with the
conjectured F_f(n) ≫ n^d (d=2) regime; the last record m=999960 gives
m²+1 = 999920001601 = 999960²+1, prime? verified prime.

## Method

1. Allocate val[m]=m²+1 (uint64) for m=1..N.
2. Sieve primes p ≤ N.
3. p=2: divide val[m] for odd m.
4. For each prime p ≡ 1 (mod 4): compute r with r²≡-1 (mod p); divide val[m] by p
   for m in the two residue classes r, p-r mod p.
   Primes p ≡ 3 (mod 4) never divide m²+1, skipped.
5. After all primes ≤ N, any remaining val[m]>1 is a single prime > N, because
   m²+1 ≤ N²+1 and two factors > N would exceed it. (For N=10^6, N²+1≈10^12.)
6. Track per-m largest prime factor; running maximum gives F(N) and records.

Complexity ~ O(N log log N); memory ~ 16 MB. Runs in < 1 min for N=10^6 with
2 threads not needed (single thread), nice 10.

## Independent verification

- `code/verify.py`: naive trial-division factorization for N≤10000 reproduces all
  842 records and F(10000)=99800101, matching OEIS A219586 table.
- `code/verify_indep.cpp`: independent per-m factorization by trial division up to
  sqrt(m²+1) for N=100000 reproduces all 6657 records and F=9999200017.
- All 54111 record primes pass deterministic Miller-Rabin (valid for <3.3e24).
- Every record prime p divides m²+1 for its m (checked).
- Cross-check vs OEIS A219586 (published table to n=10000): F(10000)=99800101 matches.

## Novelty / Context

Published table for this exact sequence (OEIS A219586, "Greatest prime factor of
Product_{x=1..n}(x²+1)") goes to n=10000 (Vincenzo Librandi). OEIS A014442
(largest prime factor of n²+1) is related. No published exact values beyond
~10^4 found. MathMining has no submission for problem 976. Our computation
extends the exact table to 10^6.

Sources:
- Problem page: https://www.erdosproblems.com/976
- Forum thread: https://www.erdosproblems.com/forum/discuss/976 (comments by Przemek Chojecki
  listing bounds: Hooley 1967 P(n²+1)≥n^{11/10}, Merikoski 2019 ≥n^{1.279}, Carella 2025 ≥x^{3/2})
- OEIS A219586: https://oeis.org/A219586
- OEIS A014442: https://oeis.org/A014442
- MathOverflow: https://mathoverflow.net/questions/337291
- Carella, "Largest Prime Factors of Quadratic Polynomials", arXiv:2308.10075

## Limitations

- Single polynomial x²+1 only; general f not addressed.
- Results are exact arithmetic, no asymptotic proof.
- Computation single-threaded; N=10^6 took <1 min.
- No claim about open conjecture F≫n^{1+c}; data consistent with n² scaling
  at this range.

## Reproduction

    cd erdos/976
    g++ -O2 -std=c++17 -o code/compute code/compute.cpp
    cd results && ../code/compute 1000000
    python3 ../code/verify.py 10000

## Files

- `code/compute.cpp` — main computation
- `code/verify.py` — naive verification (Python)
- `code/verify_indep.cpp` — independent C++ verification
- `results/F_values.txt`, `results/records.csv`
- `logs/run.log`
- `manifest.sha256`
