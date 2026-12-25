# Erdős #145 — exact finite second moments and gap distributions of squarefree numbers

**Status: PARTIAL (exact finite computation; no proof of the limit).**
This package computes exact integer gap statistics for consecutive squarefree
numbers up to \(X=10^{10}\), including the requested table at
\(10^6,10^7,10^8\), and verifies the range up to \(10^7\) with a second,
independent algorithm. It does not prove that the limit in Erdős #145 exists,
nor any statement about all \(x\).

## Problem

[erdosproblems.com/145](https://www.erdosproblems.com/145), verbatim:

> Let \(s_1<s_2<\cdots\) be the sequence of squarefree numbers. Is it true
> that, for any \(\alpha \geq 0\),
> \[
> \lim_{x\to\infty}\frac{1}{x}\sum_{s_n\leq x}(s_{n+1}-s_n)^\alpha
> \]
> exists?

## Conventions (important)

Let \(s_1=1<s_2=2<\cdots\) be the positive squarefree numbers and

- \(N(X)=\#\{n:s_n\le X\}\);
- \(g_n=s_{n+1}-s_n\);
- \(Q_2(X)=\sum_{s_n\le X} g_n^2\);
- \(L_2(X)=Q_2(X)/X\) (the normalization in the problem);
- \(G_2(X)=Q_2(X)/N(X)\) (mean squared gap per gap);
- mean gap \(= \frac1{N(X)}\sum_{s_n\le X}g_n\).

There are exactly \(N(X)\) gaps in \(Q_2(X)\): every gap whose left endpoint
satisfies \(s_n\le X\). The **last gap is the crossing gap** from the last
squarefree number \(\le X\) to the first squarefree number \(>X\). It is
included, exactly as in the problem's sum. For each listed \(X=10^k\)
(\(k=4,\dots,10\)), the first squarefree number above \(X\) happens to be
\(X+1\), so the telescoping sum of gaps is \(X\); the squared sum is the
nontrivial quantity reported below. No internal-only-gap convention is used.

## Exact results

File: `results/moments.csv`.

| \(X\) | \(N(X)\) | \(Q_2(X)\) | \(L_2(X)=Q_2/X\) | \(G_2(X)=Q_2/N\) | max gap |
|---:|---:|---:|---:|---:|---:|
| 10,000 | 6,083 | 20,364 | 2.036400000000 | 3.347690284399 | 6 |
| 100,000 | 60,794 | 204,128 | 2.041280000000 | 3.357699773004 | 7 |
| 1,000,000 | 607,926 | 2,040,726 | 2.040726000000 | 3.356865802746 | 8 |
| 10,000,000 | 6,079,291 | 20,407,078 | 2.040707800000 | 3.356818747449 | 10 |
| 100,000,000 | 60,792,694 | 204,071,106 | 2.040711060000 | 3.356836036909 | 10 |
| 1,000,000,000 | 607,927,124 | 2,040,711,434 | 2.040711434000 | 3.356835636108 | 12 |
| 10,000,000,000 | 6,079,270,942 | 20,407,099,032 | 2.040709903200 | 3.356833282592 | 12 |

The mean gap at \(X=10^{10}\) is \(1.644934087558554\), close to
\(\pi^2/6=1.644934066848226\ldots\), as expected from density
\(6/\pi^2\). Across \(10^6\)–\(10^{10}\), \(L_2(X)\) stays in
\([2.0407078,2.0407260]\). This is numerical stability only, not a proof of
convergence.

### Gap counts for \(X=10^6,10^7,10^8\) (and larger)

Exact counts; each row sums to \(N(X)\). Full files:
`results/gap_distribution_<X>.csv` (with fractions).

| \(X\) | gap 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| \(10^6\) | 322,619 | 197,189 | 71,626 | 14,979 | 938 | 509 | 63 | 3 | 0 | 0 | 0 | 0 |
| \(10^7\) | 3,226,343 | 1,971,522 | 716,584 | 149,793 | 9,349 | 5,004 | 652 | 41 | 2 | 1 | 0 | 0 |
| \(10^8\) | 32,263,377 | 19,714,718 | 7,166,121 | 1,497,706 | 93,929 | 50,034 | 6,347 | 441 | 16 | 5 | 0 | 0 |
| \(10^9\) | 322,634,281 | 197,147,046 | 71,660,011 | 14,978,839 | 938,406 | 500,879 | 62,639 | 4,820 | 134 | 65 | 3 | 1 |
| \(10^{10}\) | 3,226,340,896 | 1,971,471,225 | 716,601,136 | 149,788,768 | 9,384,940 | 5,006,517 | 627,946 | 47,579 | 1,279 | 617 | 31 | 8 |

The empirical fractions for gaps 1 and 2 at \(10^{10}\) are
0.5307118118 and 0.3242940221, consistent with the known limiting densities
\(0.530711\ldots\) and \(0.324294\ldots\) recorded in OEIS A076259.
Record gaps are also consistent with OEIS A020753/A020754: the maximum is
10 at \(10^8\) (the first gap 12 is at 221,167,421), and 12 at \(10^9\) and
\(10^{10}\) (the first record gap 13 is at 47,255,689,914).

## Method

`code/sqfree_moments.c` uses a segmented squarefree sieve: for each block it
marks every multiple of \(p^2\) for primes \(p\le\sqrt R\), so a number remains
unmarked iff it is squarefree (1 is kept). It scans upward once, accumulates
exact `uint64_t` counts and squared gaps, and snapshots at the first squarefree
number greater than each requested \(X\), thereby including the crossing gap.
It runs single-threaded (`nice -n 10`); the final run took **40.91 s** and
**9,316 KB** maximum RSS.

## Independent verification

`independent_verification/verify_sqfree.py` is a different implementation and
language (Python, stdlib only):

1. **OEIS control.** It reads bundled copies of the OEIS b-files for A005117
   (60,794 squarefree numbers through 99,998) and A076259 (first 10,000 gaps),
   checks every A005117 entry is squarefree by trial division, checks
   completeness through 10,000 independently, checks all 10,000 published gaps,
   and reconstructs the exact \(X=10,000\) distribution.
2. **Different algorithm up to \(10^7\).** It computes \(\mu(n)\) with an Euler
   linear sieve (least-prime-factor recurrence) and identifies squarefree
   numbers by \(\mu(n)\ne0\), rather than marking multiples of \(p^2\). It
   reproduces exactly (integers and histograms) the C output at
   \(X=10^4,10^5,10^6,10^7\).
3. **Consistency for all reported \(X\)** up to \(10^{10}\): histogram totals,
   \(\sum g c_g\), \(\sum g^2 c_g\), max gap, telescoping identity and stored
   decimal columns all agree with `results/moments.csv`.

Observed log: `logs/independent_verification.log` — `ALL INDEPENDENT CHECKS
PASSED`, 9.25 s, 40,376 KB maximum RSS.

## Reproduction

```sh
cd /home/alexis/Documentos/git/General/erdos/145
gcc -O3 -march=native -std=c11 -Wall -Wextra \
  -o /tmp/opencode/145/sqfree_moments code/sqfree_moments.c -lm
nice -n 10 /tmp/opencode/145/sqfree_moments results \
  10000 100000 1000000 10000000 100000000 1000000000 10000000000
OMP_NUM_THREADS=1 nice -n 10 python3 independent_verification/verify_sqfree.py
find . -type f ! -name manifest.sha256 | LC_ALL=C sort \
  | xargs sha256sum > manifest.sha256
sha256sum -c manifest.sha256
```

Logs: `logs/run_main.log` (compile/run stdout and timings),
`logs/independent_verification.log`, `logs/source_checks.log` (live source
fetches, hashes and parsed excerpts).

## What this extends, and what it does not

The checked live sources document asymptotic/α-range results and initial OEIS
sequences, but no exact finite table of \(L_2(X)\) or complete finite gap
histograms at these cutoffs was found in those sources. This package adds an
exact, reproducible table through \(10^{10}\) (100× beyond the requested
\(10^8\)) with integer counts and a second-algorithm verification through
\(10^7\). No exhaustive priority search was done, so no claim is made that no
finite table exists elsewhere.

Not established here: any limit theorem, any new proof for #145, any argument
for all \(x\), or verification by the second implementation above \(10^7\).
The source pages themselves differ in their recorded status: erdosproblems.com
(accessed 2026-12-25) lists historical bounds and a "Recent developments" line
that "The resolution of the ABC conjecture makes Granville's proof
unconditional", while erdosproblemaday.com (Open, database updated 2025-08-31)
still says no proof/disproof is known. This computation takes no position on
that proof-status question.
