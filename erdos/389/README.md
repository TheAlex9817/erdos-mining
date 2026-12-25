# Erdős Problem #389 — exact second-smallest witnesses for n = 1..21

**Status: PARTIAL exact finite computation. This does not solve Erdős Problem #389.**

Problem statement (erdosproblems.com/389, asked by Erdős and Straus):

> Is it true that for every \(n \ge 1\) there is a \(k \ge 1\) such that
> \[
> n(n+1)\cdots(n+k-1) \mid (n+k)\cdots(n+2k-1)?
> \]

The live frontier as of 2026-12-25 is: exact minimal \(k\) (OEIS A375071) for
\(n=1,\dots,29\) (largest \(N=n+k-1=18{,}253{,}129{,}921{,}842\) at \(n=28,29\)),
valid upper-bound witnesses for \(n=30,\dots,35\) (from A375077/L. Jack and the
erdosproblems forum; largest \(N=20{,}021{,}368{,}432{,}952{,}099\) at \(n=34,35\)),
and no known witness for \(n\ge 36\). Minimality for \(n\ge30\) is out of reach
of this package (the needed scans are \(3.6\cdot10^{14}\) to \(2.0\cdot10^{16}\)
in \(N\)). The general existence question is still marked open by the community
database, though the erdosproblems page links a recent formalisation claiming
a positive proof; we do not use or assess that proof here.

## The claim

We give the **exact second-smallest witness** \(k_2(n)\) (and the complete pair
of first two witnesses) for every \(1 \le n \le 21\). The values \(k_1(n)\) for
\(n\le21\) agree with OEIS A375071 and are not new. The \(k_2(n)\) values for
\(n=6,\dots,21\) were not found in the checked live sources; \(n=2,3,4,5\)
match examples posted on the erdosproblems forum by old-bielefelder
(2025-12-19), and \(n=1\) is trivial. For \(n=22,23\), the second witnesses
\((22,34716149191)\), \((23,34716149190)\) had been stated by Leandre Jack
(2026-09); we independently reproduce them with the public governor sieve and
check their arithmetic, but we did **not** run the independent exact scanner
over that full \(1.7\cdot10^{10}\) interval.

Writing \(a=n-1\) and \(N=n+k-1\), the condition is
\[
D_p(N) := v_p(a!) + v_p((2N-a)!) - 2v_p(N!) \ge 0
\quad\text{for every prime }p,
\]
equivalently \(\binom{2N}{a}\mid\binom{2N}{N}\).

| n | k1 (OEIS) | N1 | k2 (new for n≤21) | N2 |
|---:|---:|---:|---:|---:|
| 1 | 1 | 1 | 2 | 2 |
| 2 | 5 | 6 | 14 | 15 |
| 3 | 4 | 6 | 13 | 15 |
| 4 | 207 | 210 | 457 | 460 |
| 5 | 206 | 210 | 456 | 460 |
| 6 | 2475 | 2480 | 3473 | 3478 |
| 7 | 984 | 990 | 2474 | 2480 |
| 8 | 8171 | 8178 | 40915 | 40922 |
| 9 | 8170 | 8178 | 44247 | 44255 |
| 10 | 45144 | 45153 | 185880 | 185889 |
| 11 | 45143 | 45153 | 185879 | 185889 |
| 12 | 3648830 | 3648841 | 3953069 | 3953080 |
| 13 | 3648829 | 3648841 | 3953068 | 3953080 |
| 14 | 7979077 | 7979090 | 9345076 | 9345089 |
| 15 | 7979076 | 7979090 | 9345075 | 9345089 |
| 16 | 58068862 | 58068877 | 101130014 | 101130029 |
| 17 | 58068861 | 58068877 | 101130013 | 101130029 |
| 18 | 255278295 | 255278312 | 339949235 | 339949252 |
| 19 | 255278294 | 255278312 | 339949234 | 339949252 |
| 20 | 1019547825 | 1019547844 | 8349439751 | 8349439770 |
| 21 | 1019547824 | 1019547844 | 8349439750 | 8349439770 |
| 22 | 17609764973 | 17609764994 | 34716149191 | 34716149212 |
| 23 | 17609764972 | 17609764994 | 34716149190 | 34716149212 |

Machine-readable table: `results/second_witnesses.tsv`; explicit failing
primes at \(N_2-1\): `results/failure_primes.tsv`; scan log summary:
`results/exhaustive_summary.json`.

## Method and completeness argument

1. **Candidate-prime lemma.** If \(D_p(N)<0\), then \(p\) divides some
   \(N-r\) with \(0\le r<a/2\). Hence it is sufficient to evaluate \(D_p\) at
   the prime divisors of the \(h=\lceil a/2\rceil\) numbers
   \(N,N-1,\ldots,N-h+1\).
2. **Necessary large-prime obstruction.** If \(p>a\), \(p\mid m=N-r\) with
   \(2r<a\), and \(p^2>2m\), then \(D_p(N)=-1\). Indeed
   \(2N-a<2m\), so only the \(q=p\) Legendre term occurs, and it is \(-1\)
   because \(N\bmod p=r\) and \(2r<a\). Thus any witness requires every one
   of the \(h\) block numbers to have no prime factor \(p>a\) with \(p^2>2m\).
3. **Scanner `code/exact_scan.c`.** A segmented sieve marks all integers
   violating the necessary obstruction, slides an \(h\)-window, and evaluates
   each surviving candidate exactly by factoring the block and checking
   \(D_p\ge0\) for every prime divisor. It is exact (not heuristic): the
   obstruction only rejects proved non-witnesses.
4. **Second independent engine.** `code/e389_sieve_reference.c` is the public
   governor-sieve implementation of Leandre Jack (from
   github.com/leandrejack-afk/erdos-computations, `e389`), using the same
   Kummer/one-carry reduction but a different sieve/threshold architecture.
   Both engines agree on every first and second witness reported here.
5. **Verification.** `code/verify.py` (stdlib only, independent of both C
   implementations) checks: OEIS first values; every first/second witness by
   exact Legendre valuations plus Kummer carry-count cross-check; explicit
   failing prime at \(N_2-1\) (i.e. \(k_2-1\)); scanner log entries; full
   independent brute-force enumeration for \(n\le9\); and file-size limits.

## Reproduction

```sh
# compile exact scanner (single-threaded; run nice -n 10)
cc -O3 -march=native -std=c11 -o code/exact_scan code/exact_scan.c -lm

# each pair scan [N1+1, N2] (see logs/commands.txt for full list)
nice -n 10 ./code/exact_scan 20 1019547845 8349439771 --pair

# reference governor sieve for n=22,23 (published values)
cc -O3 -march=native -std=c11 -pthread -o code/e389_sieve \
   code/e389_sieve_reference.c -lm
nice -n 10 ./code/e389_sieve 22 17609764995 40000000000 -t 1

python3 code/verify.py | tee logs/independent_verify.log
find . -type f ! -name manifest.sha256 | LC_ALL=C sort | xargs sha256sum > manifest.sha256
sha256sum -c manifest.sha256
```

All heavy runs were done single-threaded with `nice -n 10`, RAM well below
1 GB, and scratch files kept in `/tmp/opencode/389`; no file in this package
is above 100 MB. Exact command/output records are in `logs/`.

## What we checked

- Live sources fetched 2026-12-25: `mathmining.xyz` RAW contains the single
  row `s4824x|389|2026-12-20|David Balsa|PARTIAL|VERIFIED`; problem 389 is
  not in NOORIG; no `thealex9817` row. `erdosproblemaday.com/problem/389`
  lists only submission `s4824x` (recomputation of \(k_{\min}\) for \(n\le21\),
  values already in OEIS A375071). OEIS A375071 b-file has 29 terms
  (\(n=1..29\)); A375077 has 16 terms giving the \(n=30..35\) upper witnesses.
- The erdosproblems.com/389 forum records exact minimality for \(n=28,29\)
  and valid witnesses \(n=30..35\) (including the corrected \(n=34,35\)
  values; the earlier forum values fail at \(p=67\)).
- Our exact scanner was run on the full interval \((N_1,N_2]\) for every pair
  \(n=2..21\) (see logs; for \(n=20,21\) that is \(7.33\cdot10^9\) integers,
  558 s) and found \(N_2\) as the first witness after \(N_1\); \(n=1\) is
  trivial directly (k=1,2).
- Two independent C engines agree on all \(n=1..23\) first/second witnesses
  and on the published \(n=22,23\) second values.
- `verify.py` independently verifies all arithmetic, failure primes at
  \(N_2-1\), small-\(n\) brute force, and scan logs.

## Not checked

- No new minimal \(k\) beyond \(n=29\); no attempt at the \(n\ge30\)
  minimality scans (far beyond limits).
- No witness beyond \(n=35\) and no claim about general existence.
- The \(n=22,23\) second values are not independently re-scanned over the
  full \(1.71\cdot10^{10}\) interval by `exact_scan.c`; they are reproduced
  by the governor sieve and verified arithmetically.
- We did not assess the recent formalisation claiming a positive proof of
  the full problem, nor Ulas (2013) beyond the frontier data available in the
  live sources.
- No human peer review and no Lean/formal verification of this finite table.

## Context

Erdős Problem #389 asks whether for every \(n\ge1\) some \(k\ge1\) gives
\(n(n+1)\cdots(n+k-1)\mid(n+k)\cdots(n+2k-1)\). OEIS A375071 records the
minimal \(k\) (offset 0, index \(n-1\)): 29 terms through \(n=29\), with the
last exact-pair value \(18{,}253{,}129{,}218{,}142\) for \(N\) at \(n=28,29\).
The #389 discussion asked for the second-smallest \(k\) (old-bielefelder,
2026-02-05), and an earlier post by the same user listed second examples for
\(n=2,3,4,5\). Leandre Jack gave second witnesses for \(n=22,23\) in a private
scan (README, 2026-09), noting the scan log was not included. This package
fills the second-witness table for \(n\le21\) with exhaustive interval scans
and independent arithmetic verification, and corroborates \(n=22,23\).

Sources: https://www.erdosproblems.com/389 ,
https://erdosproblems.com/forum/discuss/389 ,
https://erdosproblemaday.com/problem/389 ,
https://erdosproblemaday.com/submission/s4824x ,
https://oeis.org/A375071 , https://oeis.org/A375077 ,
https://mathmining.xyz ,
https://github.com/leandrejack-afk/erdos-computations/tree/main/e389 .
