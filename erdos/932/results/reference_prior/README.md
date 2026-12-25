# Erdős Problem #932 — complete census up to 10^12 of prime gaps containing two "gap-smooth" integers

**Problem (erdosproblems.com/932; Formal Conjectures `ErdosProblems/932.lean`).** Let p_r be the r-th prime. Are there
infinitely many r such that at least two integers p_r < n < p_{r+1} have all their prime factors < p_{r+1} − p_r?
(OEIS A387863 lists such primes p_r, A387864 the indices r.) The question remains open; this is data.

## Results

Call a prime p "good" if, with q the next prime and g = q − p, at least two integers n ∈ (p, q) have all prime factors < g.

| X | good primes p < X | π(X) |
|---|---|---|
| 10^8 | 9,587 | 5,761,455 |
| 10^9 | 22,369 | 50,847,534 |
| 10^10 | 47,404 | 455,052,511 |
| 10^11 | 91,959 | 4,118,054,813 |
| 2·10^11 | 110,778 | 8,007,105,059 |
| 3·10^11 | 123,322 | 11,818,439,135 |
| 4·10^11 | 132,763 | 15,581,005,657 |
| 5·10^11 | 140,423 | 19,308,136,142 |
| 6·10^11 | 146,874 | 23,007,501,786 |
| 7·10^11 | 152,638 | 26,684,074,310 |
| 8·10^11 | 157,806 | 30,341,383,527 |
| 9·10^11 | 162,448 | 33,981,987,586 |
| 10^12 | **166,597** | 37,607,912,018 |

- Per block of 10^10 the count keeps falling slowly but never vanishes: 2,402 in [10^11, 1.1·10^11), 439 in [0.99·10^12, 10^12).
- Largest good prime below 10^12: 999,954,656,971 (gap 112).
- Number of qualifying n per good prime (below 10^12): 2: 160,122; 3: 5,730; 4: 599; 5: 107; 6: 23; 7: 11; 8: 2; 9: 2; 10: 1 (p = 31,397, gap 72). Above 10^11 the maximum is 4 (73,537 with 2, 1,060 with 3, 41 with 4).
- Good primes with at least 3 such n: 6,475 below 10^12 (5,374 below 10^11).
- Largest gap met: 540 (after 738,832,927,927), the known maximal gap, which is below the smoothness bound 1000 used, so no case can be missed.
- Full list (p, g, number of qualifying n): `terms_below_1e12.txt.gz`. Counts per 10^10 block: `g932_blocks_*.txt`.

## Earlier data

- OEIS A387863/A387864 (C. W. Wu): b-files of 10,000 terms (to 1.1·10^8).
- github.com/senamakel/conjectures-lean (PR 85): Lean-verified census to 1.5·10^8.
- A. Menauges, erdosproblemaday submission 3xqnac (30 Nov 2026), counts to 10^11, verdict PARTIAL because the
  code was not published. **Our independent run reproduces all his numbers exactly**: 9,587 / 22,369 / 47,404 /
  91,959 at 10^8–10^11, all ten per-10^10 block counts, 5,374 primes with ≥ 3 integers, and the record 10 after 31,397.

New here: 10^11 < X ≤ 10^12 (74,638 more good primes) and public code for the whole range.

## Method

`g932.c` (C/OpenMP): segmented sieve in segments of 2^22. Per segment: (i) odd-only prime sieve by the primes up to
√X; (ii) for each n, the scaled log₂ of the part of n made of odd primes < 1000 (with prime powers) and the largest
such prime; the power of 2 is added with a trailing-zero count. A composite n inside a gap (p, q) with g = q − p ≥ 4
is a candidate only if its smooth part is essentially all of n (rounding margin 24 units of 1/4 bit, more than the
worst accumulated rounding) and its largest small prime is < g; every candidate is confirmed exactly by dividing out
the primes < g. The rare gaps that straddle a segment boundary are handled by exact division. Each block reports its
prime count (the first run starts at 2, so its block labels are k·10^10+2; π is checked at those points and
exactly at every 10^11).
Build: `gcc -O3 -march=native -fopenmp -o g932 g932.c -lm`. Run: `./run.sh` (ten blocks of 10^11, about 2 h 15 min
on 4 cores; it writes blk_i.txt and terms_i.txt, published here as g932_blocks_i.txt and terms_below_1e12.txt.gz).

## Checks

- π(X) exact at every 10^11 up to 10^12 (π(10^12) = 37,607,912,018), and the maximal gap 540 found where it is known.
- The first 9,587 terms equal the OEIS A387863 b-file range; the counts to 10^11 equal Menauges' independent run.
- `v932.c`: independent program (deterministic Miller–Rabin for primes, plain trial division for smoothness, no sieve).
  Identical list for p < 3·10^6 and on four windows of length 5·10^7 starting at 1.5·10^11, 2.5·10^11, 5·10^11 and
  0.99995·10^12 (see `v932_windows.txt`).
- Blind review by a separate Claude agent: code review (exact worst-case rounding shortfall of the log-sum is 8.5
  units, far below the margin 24; boundaries; no overflow); its own residual-sieve program written from scratch
  reproduces the whole list below 10^11 line for line (and the OEIS b-file), and six windows above 10^11 (about 5·10^9
  in total, crossing block and run boundaries and containing the gap 540); every one of the 166,597 listed terms was
  re-checked with sympy (0 failures). Verdict: correct. Above 10^11, missed terms are excluded by the method and by
  these window comparisons, not by a second full run.

Claude Opus (Anthropic) wrote the programs and the text; a separate Claude agent reviewed them blind.

## Second session (independent recheck, 24 Dec 2026)

A separate session, on another machine and without the authors' conversation, counted 166,597 terms in `terms_below_1e12.txt.gz` and rechecked 43 of them (40 at random plus the last three) from the definition with its own Python program (Miller–Rabin for primality, direct smoothness test for each n in the gap): 0 differences.
