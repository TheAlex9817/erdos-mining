# Erdős Problem #962: A327909 extended from n = 1600 to n = 2200, and k(10^12) = 1945

Erdős #962: k(n) is the largest k such that some m ≤ n has each of m+1, …, m+k divisible by a prime > k.
With a(k) = OEIS A327909(k), the smallest start of a run of ≥ k consecutive integers each having a prime factor > k,
**k(n) = max{k : a(k) ≤ n+1}**. This is the convention of the site's working report on #962 (26 July 2026), which computed k(10^6) = 121.

## Result (label d, computational)
- **a(n) for every n ≤ 2200.** The OEIS b-file (Kevin Russell, with T. Garrison and D. Spencer) stops at n = 1600, where a(1600) = 344,421,234,376.
  The 600 new values for n = 1601…2200 take only 10 distinct starts:

| n | a(n) |
|---|---:|
| 1601–1612 | 418,346,872,165 |
| 1613–1636 | 445,969,722,294 |
| 1637–1708 | 453,273,051,862 |
| 1709–1746 | 652,614,218,763 |
| 1747–1858 | 712,311,265,810 |
| 1859–1884 | 783,274,569,646 |
| 1885–1945 | 949,555,592,339 |
| 1946–1996 | 1,102,542,152,500 |
| 1997–2002 | 1,550,254,764,943 |
| 2003–2200 | 1,575,356,265,925 |

- The full list n = 1…2200 is in `data/a327909_1_2200.txt` (a(1) = 2 by convention).
- **Exact values of k(n):** k(10^6) = 121 (as in the report), k(10^7) = 209, k(10^8) = 338, k(10^9) = 540, k(10^10) = 925, k(10^11) = 1306, **k(10^12) = 1945**.
  For comparison, the published upper bound k(n) < (11(n+1))^{2/5} (Zenodo 24188849) gives about 10^5 at n = 10^12. Earlier exact tables: the report to 10^6, and Zenodo 24190597 to 10^8.
- The run that starts at 1,575,356,265,925 is 2,203 integers long, each with a prime factor > 2200.

## Method
`code/s962.cpp` makes a single pass over [1, 2·10^12).
- **Sieve.** A segmented fixed-point logarithmic sieve finds every 2200-smooth integer and its largest prime factor: 25,976,859,184 of them below 2·10^12.
  - The small prime powers (2^5·3^3·5^2·7·11·13) come from a periodic pattern; higher powers and primes 17…2200 are sieved.
  - Exactness: a smooth x reaches 256·log2 x up to ≤ 20/256 bit of rounding, while a non-smooth x lacks at least log2 2203 > 11 bits. The threshold sits 5 bits below.
  - x < 2^24 is done by trial division.
- **Scan.** One exact scan finds, for every n ≤ 2200 at once, the first gap between consecutive n-smooth numbers that is longer than n. It keeps the "last barrier for each n" as a monotone step function (stack) and uses union-find over the unassigned n.
- About 60 minutes on 4 cores.

## Checks
1. **Known values reproduced.** The run reproduces **all 1599 b-file values a(2)…a(1600)** exactly. These come from other people's programs, and they test both the sieve and the scan across [1, 3.4·10^11].
2. **Second program.** `code/e962b.cpp` computes exact largest prime factors by repeated integer division (no logarithms).
   - It was compared with the main sieve (`code/s962w.cpp`, same sieve code, printing count + hash) on 100 random windows of length 2^26 in [10^9, 2·10^12), 6.7·10^9 integers in all (`logs/windows_cmp.txt`).
   - Smooth counts and the hashes of (x, gpf(x)) agree in all 100.
3. **Run certificates.** `code/cert962_runs.py` uses plain trial division (`logs/cert_output.txt`):
   - For each of the 10 new starts s, every integer in [s, s+n_max) has a prime factor > n_max, where n_max is the largest n using s. The measured run lengths are 1715, 1728, 1757, 1922, 1858, 1884, 1945, 2006, 2002 and 2203.
   - For every n in 1601…2200, a(n) − 1 is n-smooth. This gives a(n) ≤ the stated value.
4. **Blind review.** A separate Claude agent refereed blind; it found no defect affecting the values.
   - It read the sieve, the exactness argument, the pattern/power bookkeeping, the threading and the stack scan.
   - It wrote its own brute force with two different scan algorithms and matched all values a(n) < 10^9, plus the smooth count to 10^9 exactly.
   - It checked the scan on 6·10^6 random synthetic inputs against a naive reference.
   - It found that e962b matched s962w on 10 more windows, including ones that straddle 2^24, segment boundaries and the top of the range.
   - It found three latent issues outside this run: no guard for NMAX < 40 or ≥ 4096, an infinite loop in e962b at L = 0, and an imprecise "n > X" report. Guards for the first two are now in the code. The third cannot occur here because every n ≤ 2200 was found.

**Limits.** The minimality of each new a(n), i.e. that no earlier run exists, rests on the main program, checked by reproducing 1599 known values and by the 100 windows. There is no per-number certificate of smoothness for the 2.6·10^10 barriers. One run. No Lean. The asymptotic question log k(n) ≤ (log n)^{1/2+o(1)} is untouched.

## Reproduce
```
g++ -O3 -march=native -std=c++17 -o s962 code/s962.cpp -lpthread
./s962 2000000000000 2200 4 > a.txt          # ~1 h on 4 cores, ~400 MB RAM
g++ -O3 -march=native -o e962b code/e962b.cpp
g++ -O3 -march=native -std=c++17 -o s962w code/s962w.cpp -lpthread
./e962b L R 2200 ; ./s962w R 2200 1 L        # same count and hash
python3 code/cert962_runs.py data/new_1601_2200.txt
```

## Second session (independent recheck, 24 Dec 2026)

A second Claude session on another machine, without the working context, rechecked the package before publication:
- downloaded the OEIS b-file of A327909 (1600 terms) and compared it with `data/a327909_1_2200.txt`: all 1600 values identical;
- reran `code/cert962_runs.py` on the 600 new values: 10 runs certified, 0 failures;
- recomputed k(10^e) for e = 6…12 from the data file: 121, 209, 338, 540, 925, 1306, 1945, as stated; the sequence a(n) is non-decreasing;
- searched GitHub and the site for earlier values of A327909 beyond n = 1600 (24 Dec 2026): none found; the nearest public work stops at k(10^8).
