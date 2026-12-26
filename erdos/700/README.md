# Erdős Problem #700 — f(n) census extended to 10^8

**Status:** Open (questions (a) and (c) remain open; (b) settled affirmatively by Tresmontant). This package is a **partial (finite-range) computational result**: an exact census of
`f(n) = min_{1 < k <= n/2} gcd(n, C(n,k))`
for all composite `n <= 100,000,000`, extending the published `10^7` frontier.

## Result

| X | composites <= X | A402267 (f=n/Q) | Bloom (f=n/P) | A402268 (f>sqrt(n)) | sum_f |
|---:|---:|---:|---:|---:|---:|
| 10^3 | 831 | 594 | 516 | 48 | 7,088 |
| 10^4 | 8,770 | 5,493 | 5,139 | 420 | 172,073 |
| 10^5 | 90,407 | 50,841 | 49,347 | 3,190 | 4,061,117 |
| 10^6 | 921,501 | 481,268 | 475,416 | 21,806 | 94,982,694 |
| 10^7 | 9,335,420 | 4,612,695 | 4,589,754 | 157,823 | 2,230,341,181 |
| **10^8** | **94,238,544** | **44,569,176** | **44,479,616** | **1,126,457** | **52,420,325,528** |

Extremals through 10^8:
- max f(n) = 453,238 at n = 81,129,602 = 2 * 23 * 59 * 167 * 179 (f = n/179).
- max f(n)/sqrt(n) = 50.319538 at the same n.
- max f(n)*(log n)^2/n = 5.014001 at n = 172,550 (unchanged from 10^7).

## Method
- Divisibility forcing: from k*C(n,k)=n*C(n-1,k-1), if g=gcd(n,C(n,k)) then (n/g) | k, so only divisors g | n need testing.
- Kummer/Legendre digit-sum formula for v_p(C(n,k)).
- Two independent C++20 engines (SPF sieve and LPF sieve) agree bit-for-bit: identical counts and FNV-64 hash `46dc872f5ac5c7f7`.

## Verification
- `python3.14 verify.py` passes (direct `math.comb` vs Kummer for n<=200; decade counts at 10^3/10^4; extremal witnesses).
- `python3.14 verify.py --self-test` plants a fault and confirms rejection (exit 10).
- Engine B independently reproduces all counts and hash.

## Files
- `code/engine_a.cpp`, `code/engine_b.cpp`
- `results/results.json`
- `verify.py`
- `logs/` (commands, source snapshots, engine outputs)
- `manifest.sha256`

## Sources (fetched 2026-12-26 UTC)
See `logs/sources.txt` and `logs/sources.txt` for URLs, dates and SHA-256 snapshots.
Problem: https://erdosproblems.com/700
Submissions/report: https://www.erdosproblemaday.com/problem/700
MathMining: https://mathmining.xyz (problem 700 rows r3d4c8, yzwb6a, m39k45, mzpge1; none in NOORIG; no thealex9817 row)
OEIS b-files: A091963, A402267, A402268.

claim=partial
