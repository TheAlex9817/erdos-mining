# Erdős #1055 — exact census of Erdős–Selfridge prime classes up to 10^10

## Claim

A prime `p` is in class 1 if the only prime divisors of `p+1` are 2 and 3.
Otherwise `class(p) = 1 + max { class(q) : q prime, q | p+1 }`.

For all primes `p <= 10^10` (total 455,052,511 = pi(10^10)):

| class | count | least prime |
|------:|----------:|------------:|
| 1 | 66 | 2 |
| 2 | 137,037 | 13 |
| 3 | 21,318,177 | 37 |
| 4 | 135,237,003 | 73 |
| 5 | 169,186,048 | 1,021 |
| 6 | 90,617,301 | 2,917 |
| 7 | 29,918,696 | 15,013 |
| 8 | 7,121,503 | 49,681 |
| 9 | 1,307,838 | 532,801 |
| 10 | 186,089 | 1,065,601 |
| 11 | 20,749 | 8,524,807 |
| 12 | 1,873 | 68,198,461 |
| 13 | 127 | 545,587,687 |
| 14 | 4 | 1,704,961,513 |
| 15 | 0 | — |

Largest class observed is 14; no prime of class >= 15 occurs up to 10^10. The
four class-14 primes are 1,704,961,513; 7,281,416,041; 7,638,227,617; and
9,462,536,833. All 131 primes of class >= 13 are listed in
`results/high_class_ge13.txt`.

Checkpoints up to 10^9 match the published VERIFIED table exactly; see
`results/counts.txt` and `logs/census_1e10.out`.

## Method

`code/census1055.c` (single thread, C) processes odd numbers in blocks of
524,288 positions (block shift 19). In each block:

1. A segmented sieve marks primes `p` using primes up to `sqrt(N+1) = 100000`.
2. `p+1` is factored by a second segmented pass over the same odd primes `q`:
   all positions with `q | p+1` are visited; `q^v` is divided out and the
   maximum factor class is accumulated. The remaining cofactor is 1 or a prime
   `< p`.
3. Classes are computed in increasing order of `p`. Classes of primes up to
   `N/2 = 5*10^9` are stored in a 4-bit-per-odd-number table (1.25 GB);
   every residual factor class is therefore already known. The nibble table
   supports classes 0..15; the run aborts if a class exceeds 15.

The run was made with `nice -n 10`, one thread, peak RSS 1,227,480 KB
(~1.17 GiB), wall time 72 s on the shared run machine. The class array is
`O(N/8)` bytes = 1.25 GB at `N = 10^10`.

Build and run:

```
gcc -O3 -march=native -funroll-loops -o code/census1055 code/census1055.c -lm
nice -n 10 ./code/census1055 10000000000 19 13 > logs/census_1e10.out 2> logs/census_1e10.err
grep -v '^HIGH ' logs/census_1e10.out > results/counts.txt
grep '^HIGH ' logs/census_1e10.out > results/high_class_ge13.txt
python3 verify.py
```

Argument meaning: `N`, block shift (19), and minimum class to print as `HIGH`
lines (13). Logs from the actual run are in `logs/`.

## Verification

`verify.py` (Python standard library only, exit 0 iff all checks pass):

- Checks checkpoint prime totals against known `pi(10^k)` values from OEIS
  A006880: 78,498; 664,579; 5,761,455; 50,847,534; 455,052,511.
- Compares the 10^6, 10^7, 10^8 and 10^9 checkpoint tables with the published
  VERIFIED census `tyywv7` (2026-12-25, `census1055-1e9.log`): all classes
  match. The 10^9 checkpoint has 50,847,534 primes, 934+75+2 = 1011 primes of
  class >= 11, and 2 primes of class 13 with least one 545,587,687.
- Compares least primes of classes 1..13 with the published table and classes
  1..14 with the first 14 terms of OEIS A005113 (fetched 2026-12-25).
- Independently recomputes the census up to 1,100,000 by direct trial-division
  factorization of `p+1` and the defining recursion: the 10^6 counts and least
  primes through class 10 match the package.
- Independently verifies all 131 entries of `results/high_class_ge13.txt`:
  deterministic 64-bit Miller-Rabin primality, recursive class from a fresh
  factorization of `p+1`, sorted/uniqueness, class totals (127 class 13, 4
  class 14), and first occurrences (including exactly two class-13 primes
  <= 10^9, first 545,587,687).
- Negative controls: perturbed published counts, perturbed brute counts,
  perturbed first primes and a wrong high class are rejected by the same
  comparison helpers.

Actual output is in `logs/verify.log`; it ends with `ALL CHECKS PASSED`.

## Files

- `code/census1055.c` — main segmented sieve / class census implementation.
- `code/census1055` — compiled binary used for the logged run.
- `results/counts.txt` — final class counts and least primes, plus checkpoints
  at 10^6, 10^7, 10^8, 10^9, 10^10.
- `results/high_class_ge13.txt` — all 131 primes of class >= 13 (classes 13, 14).
- `logs/census_1e10.out`, `logs/census_1e10.err` — raw run output and timing.
- `logs/verify.log` — output of `python3 verify.py`.
- `logs/commands.txt` — commands and tool versions used.
- `verify.py` — independent verification script.

## Context and novelty

On 2026-12-25 the problem page `https://erdosproblemaday.com/problem/1055`
listed the current frontier: `tyywv7` (David Balsa, VERIFIED 2026-12-25)
counts the primes up to 10^9 in 13 Erdős–Selfridge classes (2 primes in class
13, least 545,587,687); earlier entries `pchg5n` (PARTIAL, analytic bounds)
and `k2gvf3` (VERIFIED, Lean least primes 1..7) do not give class-count tables;
`https://mathmining.xyz` was also checked for the current public frontier.
The `tyywv7` repository is
`https://github.com/davidbp87-droid/erdos-1055-selfridge-classes-1e9`.

This package strictly extends that verified 10^9 census to 10^10, adding
checkpoints at 10^10 and counts for classes 13 (127 vs 2) and class 14 (4,
least 1,704,961,513, which agrees with the known a(14) of OEIS A005113). No
earlier census beyond 10^9 was found in the sources checked; the new
contribution is the exact 10^10 table and high-class list, not any least prime
(least primes 1..14 already appear in OEIS A005113). The problem itself
(infinitely many primes in each class; behaviour of `p_r^{1/r}`) remains open;
this is finite computational data only.

Sources:
- https://erdosproblemaday.com/problem/1055
- https://erdosproblemaday.com/submission/tyywv7
- https://github.com/davidbp87-droid/erdos-1055-selfridge-classes-1e9
- https://oeis.org/A005113
- https://oeis.org/A006880
- https://www.erdosproblems.com/1055
- https://mathmining.xyz

## Limitations

- Finite census only; nothing here addresses infinitude of classes.
- The new-to-this-package range (10^9, 10^10] was computed by one C
  implementation. It was not fully re-run by a second independent complete
  implementation to 10^10; confidence rests on exact agreement of the entire
  10^9 prefix with the independently verified published table, exact
  agreement with brute force to 1.1*10^6, agreement of all 131 high-class
  primes with independent primality/class checks, and the total matching
  known `pi(10^10)`.
- Class 16 and above cannot be stored in the nibble table; the code aborts if
  a class > 15 occurs. None occurs up to 10^10 (max class 14).
- No exhaustive literature search beyond the pages listed above.
