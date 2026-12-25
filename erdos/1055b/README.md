# Erdős #1055 — exact census of Erdős–Selfridge prime classes up to 2·10^10

## Claim

A prime `p` is in class 1 if the only prime divisors of `p+1` are 2 and 3.
Otherwise `class(p) = 1 + max { class(q) : q prime, q | p+1 }`.

For all primes `p <= 2·10^10` (total 882,206,716 = pi(2·10^10)):

| class | count | least prime |
|------:|----------:|------------:|
| 1 | 68 | 2 |
| 2 | 177,259 | 13 |
| 3 | 34,671,971 | 37 |
| 4 | 247,433,553 | 73 |
| 5 | 331,702,947 | 1,021 |
| 6 | 185,742,132 | 2,917 |
| 7 | 63,448,607 | 15,013 |
| 8 | 15,583,268 | 49,681 |
| 9 | 2,953,854 | 532,801 |
| 10 | 437,080 | 1,065,601 |
| 11 | 50,848 | 8,524,807 |
| 12 | 4,781 | 68,198,461 |
| 13 | 333 | 545,587,687 |
| 14 | 15 | 1,704,961,513 |
| 15 | 0 | — |

Largest class observed is 14; no prime of class >= 15 occurs up to 2·10^10.
The four class-14 primes <= 10^10 and the eleven new ones in (10^10, 2·10^10]
are all listed in `results/high_class_ge13.txt` (348 primes of class >= 13:
333 of class 13, 15 of class 14).

New beyond the 10^10 frontier (package `erdos/1055`): 206 new class-13 primes
and 11 new class-14 primes (15 vs 4). Prefix <= 10^10 matches `erdos/1055`
exactly (class counts and all 131 high-class primes).

## Method

`code/census1055.c` (single thread, C) processes odd numbers in blocks of
524,288 positions (block shift 19). In each block:

1. A segmented sieve marks primes `p` using primes up to `sqrt(N+1)`.
2. `p+1` is factored by a second segmented pass over the same odd primes `q`:
   all positions with `q | p+1` are visited; `q^v` is divided out and the
   maximum factor class is accumulated. The remaining cofactor is 1 or a prime
   `< p`.
3. Classes are computed in increasing order of `p`. Classes of primes up to
   `N/2 = 10^10` are stored in a 4-bit-per-odd-number table (2.5 GB); every
   residual factor class is therefore already known. The nibble table supports
   classes 0..15; the run aborts if a class exceeds 15.

Run: `nice -n 10 ./code/census1055 20000000000 19 13 > logs/census_2e10.out 2> logs/census_2e10.err`
Elapsed 133.83 s wall, peak RSS 2,448,504 KB (~2.33 GiB)
(`logs/census_2e10.err`). Checkpoints at 10^6, 10^7, 10^8, 10^9, 10^10 are in
`results/counts.txt`.

## Verification

`verify.py` (Python standard library only, exit 0 iff all checks pass;
`logs/verify.log`, ALL CHECKS PASSED, 0.69 s):
- checkpoints at 10^6..10^9 match the published VERIFIED table of submission
  `tyywv7` (all classes), and prime totals match pi(10^k);
- `N = 2·10^10`, total 882,206,716 = pi(2·10^10) (known value), sum of class
  counts = total, max class 14;
- checkpoints 10^6, 10^7, 10^8, 10^9, 10^10 class counts and least primes per
  class match `erdos/1055` (reference files in `results/`);
- least primes for classes 1..14 match OEIS A005113;
- independent brute-force factorization census up to 1,100,000 reproduces
  class counts at 10^6 and least primes of classes 1..10;
- all 348 high-class primes (333 class 13 + 15 class 14): deterministic
  Miller-Rabin primality and independent recursive class computed by factoring
  p+1 with trial division by primes <= 150,000;
- prefix of the high-class list <= 10^10 equals `erdos/1055` exactly (131
  primes);
- exactly two class-13 primes <= 10^9, least 545,587,687;
- negative controls: perturbed class counts, least primes, and wrong high
  class are rejected.

## Limitations

- Finite computation only; no statement about whether classes are unbounded
  or about the infinitude of class-14 primes.
- The full range was run by one C implementation; independent checks cover the
  entire published prefix (10^6..10^10), brute force to 1.1·10^6, and
  independent class/primality verification of all 348 primes of class >= 13.
- The class table is limited to classes 0..15; class >= 16 would abort the
  run (none observed up to 2·10^10).

## Files

- `code/census1055.c`
- `results/counts.txt`, `results/high_class_ge13.txt`
- `results/reference_1055_counts_1e10.txt`,
  `results/reference_1055_high_1e10.txt`
- `logs/census_2e10.out`, `logs/census_2e10.err`, `logs/verify.log`,
  `logs/commands.txt`
- `verify.py`, `body.txt`, `manifest.sha256`

## Frontier and novelty

- Problem: https://erdosproblemaday.com/problem/1055
- OEIS A005113 (least prime in class n)
- Prior packages: `erdos/1055` (census to 10^10, class 14 with 4 primes).
- New: exact census to 2·10^10 (882,206,716 primes) extending class counts and
  the high-class list beyond 10^10; no prime of class >= 15 up to 2·10^10.
