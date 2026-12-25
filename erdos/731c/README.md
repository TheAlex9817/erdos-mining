# Erdős Problem #731 / OEIS A006197 — extension to n = 20,000,000

## Claim

Partial computational extension of OEIS A006197: extend the full exact table
of f(n) = least m >= 1 with m ∤ C(2n,n) from n <= 10,000,000 (our package
`erdos/731b`) to n <= 20,000,000, and extend the record maxima and summary
statistics.

- Full exact table: n = 1..20,000,000 (10,000,000 new terms).
- Record maxima up to 20,000,000: 41 records; the 3 new ones beyond 1e7 are
  (11032965, 439), (12348978, 449), (19791727, 461).
- Maximum f over n <= 2e7: 461 (first at n = 19,791,727).
- Mean f over n <= 2e7: 61.501325.

## Documented frontier (checked 2026-12-25)

- OEIS A006197 b-file (T. D. Noe) documents n = 1..10,000
  (https://oeis.org/A006197 , https://oeis.org/A006197/b006197.txt).
- Prior package `erdos/731b` gives exact values to n = 10,000,000.
- Problem: https://www.erdosproblems.com/731

## Method

`code/compute.cpp` (g++ -O2 -std=c++17): for each n, test m = 2,3,... using
Kummer's theorem (v_p(C(2n,n)) = number of carries adding n+n in base p);
precomputed SPF up to MAXP=2000 and MAXM=2000. Single thread, nice 10.
Run: `nice -n 10 ./code/compute 20000000 results/f_20000000.txt 2000 2000`
Elapsed 50.34 s, max RSS 4.3 MB (`logs/compute.log`).

## Validation

`verify/verify_legendre.py` (independent Legendre formula, `logs/verify.log`):

- full prefix n = 1..10,000 vs freshly fetched OEIS b006197.txt: 0 mismatches
  (10,000 terms);
- full prefix n = 1..10,000,000 vs `erdos/731b/results/f_10000000.txt.gz`:
  0 mismatches over all 10,000,001 lines (checked during verification, log in
  `logs/prefix_731b.log`);
- all 41 records checked directly with Legendre's formula: 0 mismatches;
- 300 random n in (10,000,000, 20,000,000] and 200 random n in [1, 10^7]
  checked directly: 0 mismatches;
- max and mean recomputed from the table: 461 and 61.501325.

## Files

- `results/f_20000000.txt.gz`: f(n) for n=1..20,000,000, gzip of "n f(n)" lines
  (49 MB).
- `results/records_up_to_20000000.txt`: 41 record maxima.
- `results/summary_20000000.txt`: max, mean, record count.
- `logs/compute.log`, `logs/verify.log`, `logs/prefix_731b.log`,
  `logs/commands.txt`.

## Limitations

- Data only; no proof of the asymptotic f(n) ~ exp((log n)^{1/2+o(1)}).
- Independent verification is prefix + record + sampled, not every n > 10^7.
- Single-threaded computation.

## Novelty / Context

- https://www.erdosproblems.com/731
- https://oeis.org/A006197 (b-file ends at n=10,000)
- https://oeis.org/A006197/b006197.txt
- Prior package `erdos/731b` (n <= 10,000,000).
- Erdős, Graham, Ruzsa, Straus, "On the prime factors of C(2n,n)",
  Math. Comp. 29 (1975), 83-92.

New data: 10,000,000 exact terms beyond the OEIS b-file, and 3 new record
maxima beyond the 10^7 frontier (up to f(n)=461 at n=19,791,727).
