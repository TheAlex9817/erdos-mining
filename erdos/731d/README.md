# Erdős Problem #731 / OEIS A006197 — extension to n = 30,000,000

## Claim

Partial computational extension of OEIS A006197: extend the full exact table
of f(n) = least m >= 1 with m ∤ C(2n,n) from n <= 20,000,000 (our package
`erdos/731c`) to n <= 30,000,000, and extend the record maxima and summary
statistics.

- Full exact table: n = 1..30,000,000 (10,000,000 new terms beyond 731c).
- Record maxima up to 30,000,000: 44 records; the 3 new ones beyond 2e7 are
  (21361013, 479), (21542761, 491), (22235772, 547).
- Maximum f over n <= 3e7: 547 (first at n = 22,235,772).
- Mean f over n <= 3e7: 64.320064.

## Documented frontier (checked 2026-12-25)

- OEIS A006197 b-file (T. D. Noe) documents n = 1..10,000
  (https://oeis.org/A006197 , https://oeis.org/A006197/b006197.txt).
- Prior packages: `erdos/731b` to n = 10,000,000, `erdos/731c` to
  n = 20,000,000.
- Problem: https://www.erdosproblems.com/731

## Method

`code/compute.cpp` (g++ -O2 -std=c++17): for each n, test m = 2,3,... using
Kummer's theorem (v_p(C(2n,n)) = number of carries adding n+n in base p);
precomputed SPF up to MAXP=2000 and MAXM=2000. Single thread, nice 10.
Run: `nice -n 10 ./code/compute 30000000 f_30000000.txt 2000 2000`,
then `gzip -6`.
Elapsed 133.01 s, max RSS 3,976 KB (`logs/compute.log`).

## Validation

`verify/verify_legendre.py` (independent Legendre formula, `logs/verify.log`):
- full prefix n = 1..10,000 vs OEIS b006197.txt: 0 mismatches (10,000 terms);
- full prefix n = 1..20,000,000 vs `erdos/731c/results/f_20000000.txt.gz`:
  0 mismatches over all 20,000,001 lines (`logs/prefix_731c.log`);
- all 44 records checked directly with Legendre's formula: 0 mismatches;
- 300 random n in (20,000,000, 30,000,000] and 200 random n in [1, 10^7]
  checked directly: 0 mismatches;
- max and mean recomputed from the table: 547 and 64.320064.

## Files

- `results/f_30000000.txt.gz`: f(n) for n=1..30,000,000, gzip of "n f(n)"
  lines (73 MB).
- `results/records_up_to_30000000.txt`: 44 record maxima.
- `results/summary_30000000.txt`: max, mean, record count, terms.
- `results/b006197.txt`: OEIS b-file (10,000 terms).
- `results/reference_731c_20m.txt.gz`: prior 731c table (prefix reference).
- `logs/compute.log`, `logs/verify.log`, `logs/prefix_731c.log`,
  `logs/commands.txt`.

## Limitations

- Data only; no proof of the asymptotic f(n) ~ exp((log n)^{1/2+o(1)}).
- Independent verification is prefix + record + sampled, not every n > 2e7.
- Single-threaded computation.

## Novelty / Context

- https://www.erdosproblems.com/731
- https://oeis.org/A006197 (b-file ends at n=10,000)
- https://oeis.org/A006197/b006197.txt
- Prior packages `erdos/731b` (n <= 10,000,000) and `erdos/731c`
  (n <= 20,000,000).
- Erdős, Graham, Ruzsa, Straus, "On the prime factors of C(2n,n)",
  Math. Comp. 29 (1975), 83-92.

New data: 10,000,000 exact terms beyond the 731c frontier, and 3 new record
maxima beyond 2e7 (up to f(n)=547 at n=22,235,772).
