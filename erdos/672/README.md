# Erdős #672 (products of arithmetic progressions that are perfect powers): exact bounded search

**Verdict, 2026-12-23 (UTC). PARTIAL.** This is an exact, independently
checked finite computation over three boxes. It is **not** a solution of the
problem: no counterexample was found, and the general question stays open.

## The problem

[erdosproblems.com/672](https://www.erdosproblems.com/672), verbatim:

> Can the product of an arithmetic progression of positive integers
> $n,n+d,\ldots,n+(k-1)d$ of length $k\geq 4$ (with $(n,d)=1$) be a perfect
> power?

Erdős believed not. The Formal Conjectures target is
[`FormalConjectures/ErdosProblems/672.lean`](https://github.com/google-deepmind/formal-conjectures/blob/main/FormalConjectures/ErdosProblems/672.lean),
`Erdos672.erdos_672`: there exist $k\ge 4$ and $l>1$ such that
$\prod_{i\in s} i = q^l$ is possible for a $k$-element set $s$ of the form
$s=\{n,\ldots,n+(k-1)d\}$ with $n,d>0$, $\gcd(n,d)=1$.

The exact statement searched here, for all integers in the boxes below:

> For every $k\in[4,K]$, every $1\le n\le N$, every $1\le d\le D$ with
> $\gcd(n,d)=1$: $P=\prod_{i=0}^{k-1}(n+i d)$ is **not** a perfect power
> $b^m$ ($m\ge 2$).

No Lean is involved in this directory.

## Known facts (external; none of this is claimed as new here)

From the problem page and the cited literature:

- $k=3$ is possible infinitely often: Pell equations give infinitely many
  primitive $(n,d)$ with $n(n+d)(n+2d)$ a square, e.g. $1\cdot25\cdot49=35^2$
  and $1\cdot841\cdot1681=1189^2$.
- $d=1$ (consecutive integers) is Erdős–Selfridge: never a perfect power.
- Euler: impossible for $k=4$, $l=2$. Obláth: impossible for
  $(k,l)=(5,2),(3,3),(3,4),(3,5)$. Győry–Hajdu–Saradha: $4\le k\le 5$.
  Bennett–Bruin–Győry–Hajdu: $4\le k\le 11$. **Győry–Hajdu–Pintér**
  (*Compositio Math.* 145 (2009), Theorem 1.1): impossible for
  $3<k<35$. Bennett–Siksek (*Annals of Math.* 191 (2020)): for all
  sufficiently large $k$ and prime $l>\exp(10k)$.
- Squares: no square for $5\le k\le 109$ (Hirata-Kohno–Laishram–Shorey–
  Tijdeman, Tengely; $d>1$). Cubes: no cube for $2<k<39$
  (Hajdu–Tengely–Tijdeman). Fifth powers: none for $3\le k\le 54$
  (Hajdu–Kovács).
- The July 2026 working report at
  [erdosproblemaday.com/report/672](https://erdosproblemaday.com/report/672)
  certifies, **modulo the square/cube/fifth-power theorems**, that any
  counterexample at the first unresolved lengths $k=35,\ldots,38$ has prime
  exponent $q\ge 7$ and largest term $M=n+(k-1)d$ at least
  13,357,343; 13,750,206; 47,045,881; 47,045,881 respectively. That report
  also computes an exact box $n,d\le 100$ sanity check
  (24,348 primitive progressions, 0 hits).
- The problem page notes that for integers in general (not all positive)
  Führer's example $(-6)(-1)(4)(9)=6^3$ exists, and links an external project
  claiming a negative answer for all $k\ge4$; that claim is not verified here.

Since $k\le34$ is already a theorem, the numerically new content below is the
range $k\ge35$; the smaller $k$ are included as consistency controls.

## What is verified here

Three exhaustive runs (every primitive progression in the box, no sampling),
on 16 cores:

| run | box | $k$ range | primitive APs per $k$ | APs decided | hits $k=2$ | hits $k=3$ | hits $k\ge4$ | exact decisions $k\ge4$ | time |
|---|---|---|---|---|---|---|---|---|---|
| A | $n\le10^7$, $d\le16384$ | 2..100 | 99,605,675,562 | 9,860,961,880,638 | 22,204 | 60 | **0** | 191 | 1m55s |
| B | $n\le10^8$, $d\le1024$ | 2..100 | 62,274,612,274 | 6,165,186,615,126 | 1,325 | 15 | **0** | 190 | 1m50s |
| C | $n\le10^7$, $d\le16384$ | 2..200 | 99,605,675,562 | 19,821,529,436,838 | 22,204 | 60 | **0** | 495 | 4m22s |

The three boxes together contain **25,370,197,377,027** distinct primitive
progressions (a progression is counted once even if several runs or several
$k$ cover it). "APs decided" is the number of primitive pairs per $k$ times
the number of lengths; "exact decisions $k\ge4$" is how many of those
survived the pruning lemma and were decided by full exact factorization.

**No perfect power was found for any $k\ge4$.** The only hits are the $k=2,3$
controls, e.g. $1\cdot4=2^2$, $1\cdot9=3^2$, $1\cdot25\cdot49=35^2$,
$18\cdot25\cdot32=120^2$, $49\cdot169\cdot289=1547^2$, $1\cdot841\cdot1681=1189^2$.

### Coverage of the open region ($k\ge35$)

- $k=35$..$38$: run B decides, at or above the certified height of the July
  2026 report, **53,967,223,970** ($k=35$), **53,722,888,859** ($k=36$),
  **32,988,455,575** ($k=37$) and **32,988,774,539** ($k=38$) primitive
  progressions. These counts are exact (Möbius inversion over a full period,
  checked literally for sampled $d$). Run A does not reach those heights
  (at $k=35$ its largest term is at most $10^7+34\cdot16384=10,557,056<$
  13,357,343); run B covers more than half of each length-$k$ box above the
  bound.
- $k\ge39$: no height bound is known at all. Run B decides
  62,274,612,274 primitive progressions for each $k=39,\ldots,100$, and run C
  decides 99,605,675,562 for each $k=39,\ldots,200$.
- In total, runs A/B/C decide 6,573,974,587,092 / 4,110,124,410,084 /
  16,534,542,143,292 progressions with $k\ge35$ respectively.

## Method

For a progression $n,n+d,\ldots,n+(k-1)d$ let
$P=\prod_{i=0}^{k-1}(n+i d)=\prod_p p^{e_p}$.

**Exact criterion.** $P$ is a perfect power iff $g:=\gcd_p(e_p)\ge2$
(if $g\ge2$ then $P=(\prod p^{e_p/g})^g$; if $P=b^m$ then $m\mid e_p$ for
every $p$).

**Pruning lemma (elementary, proved here).** If $\gcd(n,d)=1$, then
$\gcd(n+i d,\,n+j d)$ divides $|i-j|$. Indeed a prime $p$ dividing both
divides $(j-i)d$; if $p\mid d$ then $p\mid n$, contradicting
$\gcd(n,d)=1$; hence $p\mid j-i$. Consequently a prime $p>k-1$ divides at
most one of the $k$ terms, so its exponent in $P$ equals its exponent in
that single term. A perfect power needs every exponent $\ne1$; therefore a
progression can only work if no term has a prime $p>k-1$ with $v_p=1$. With
$Q(t)=\max\{p:\ v_p(t)=1\}$ (and $Q(1)=0$), the necessary condition for
length $k$ is $\max_{i<k}Q(n+i d)\le k-1$.

This lemma is used only to **skip** progressions. Every progression that
satisfies it for a given length is decided by the exact criterion above, i.e.
by factoring all $k$ terms and taking the gcd of all accumulated exponents.
The pruning is a necessary condition, never a heuristic: it cannot hide a
counterexample.

Implementation (`code/search672.c`, C11): smallest-prime-factor sieve up to
$N+(K-1)D$; the $Q$ array; candidate first terms with $Q(n)\le K-1$; for each
$d$ and candidate $n$ with $\gcd(n,d)=1$, extend the progression, tracking
the running maximum of $Q$, and run the exact check whenever the necessary
condition holds. No randomness and no floating point are used.

## Independence and how the computation is checked

Three implementations, with different algorithms:

- `code/search672.c` (primary, pruned, SPF sieve, hash accumulator).
- `code/search672.py` (Python, **unpruned**: every progression in the box is
  fully factored by trial division and decided by a dict of exponents).
- `code/verify672.py` (Python, **different criterion**: decides
  "is $P$ a perfect power" with exact big-integer arithmetic by computing
  Newton integer $q$-th roots of the full product for every prime
  $q\le\log_2 P$; a perfect power always has a prime exponent).

Observed agreements:

- Exhaustive small boxes, C vs unpruned reference vs big-integer criterion,
  with identical hit sets:
  $N=400,D=48,k\le10$ (42 hits), $N=150,D=12,k\le40$ (8 hits);
  C vs unpruned reference also on $N=2000,D=128,k\le20$ (118 hits).
  The first two boxes include the $k=4..40$ range, where every C exact
  decision is independently re-decided by the big-int criterion.
- All recorded hits of runs A/B/C (22,264 / 1,340 / 22,264 entries) were
  re-verified: the recorded exponent gcd is the true gcd of the factorized
  product, and $b^g=P$ with the reconstructed base $b$.
- Run C was re-run with a dump of every exactly decided progression (64,503
  of them, 495 with $k\ge4$): re-run outputs are byte-identical to the
  committed certificates, and the big-integer criterion agrees with every
  single decision (see `logs/verify_runC_dump.log`).
- 600 random primitive progressions across the three boxes: 0 perfect
  powers, by the big-integer criterion.
- Aggregate counts: `cnt(N,d)=\#\{n\le N:\gcd(n,d)=1\}$` in `counts_d.txt`
  was re-derived by literal period enumeration for all $d\le4096$ and 64
  sampled larger $d$, and the per-$k$ "checked" totals equal $\sum_d
  \operatorname{cnt}(N,d)$.
- Cross-run consistency: run A restricted to $d\le1024$ equals run B
  restricted to $n\le10^7$ (1,340 hits, identical); run A and run C agree on
  every $k\le100$ summary line and hit.
- Fixed controls of the exact decision routine (`search672 selftest`),
  including non-primitive APs that *are* perfect powers:
  $105\cdot315\cdot525\cdot735=105^5$ ($k=4$) and
  $120\cdot240\cdot360\cdot480\cdot600=120^6$ ($k=5$), plus known
  non-powers such as $1\cdot2\cdot\ldots\cdot100$.

## Exact commands

```
./run_all.sh                # everything, ~15 min on 16 cores
./run_all.sh --verify-only  # only the checks, ~4 min
```

or manually:

```
gcc -O3 -march=native -fopenmp -std=c11 -o /tmp/search672 code/search672.c
/tmp/search672 selftest
/tmp/search672 box 10000000 16384 2 100 certificates/runA
/tmp/search672 box 100000000 1024 2 100 certificates/runB
/tmp/search672 box 10000000 16384 2 200 certificates/runC
python3 code/verify672.py hits certificates/runA/hits.txt
```

## Limits and what is NOT decided

- Everything here is a finite-box statement. The problem outside the boxes is
  untouched; no counterexample was found but the conjecture is not proved.
- The boxes are rectangular in $(n,d)$, not "all progressions with largest
  term $\le H$" regions.
- $k\le34$ is a published theorem (Győry–Hajdu–Pintér); the runs only
  confirm consistency there. Nothing is claimed as new mathematics.
- The height bounds for $k=35..38$ are cited from the July 2026 working
  report (modulo the square/cube/fifth power theorems); they are not
  reproved here. The counts above only say how much of that region this box
  covers.
- A hit would be a candidate counterexample needing separate verification;
  none was found, so no such verification is needed.
- The shared trusted base: the C and Python toolchains, the exact integer
  arithmetic as written, and the elementary lemma proved above. The three
  implementations were written in the same session.
- No novelty is claimed. Every literature statement is prior work.

## Files

- `README.md` — this report.
- `body.txt` — short submission text; `links.txt` — sources.
- `code/search672.c` — primary exact searcher (pruned, OpenMP optional).
- `code/search672.py` — unpruned exact Python reference.
- `code/verify672.py` — independent big-integer verifier and count checker.
- `run_all.sh` — reproduction script; `hashes.txt` — SHA-256 of all evidence.
- `certificates/runA|runB|runC/` — `params.txt`, `summary_k.txt`,
  `counts_d.txt`, `hits.txt` for each run; `runC_decisions_kge4.txt` holds the
  495 exactly decided progressions with $k\ge4$ of run C.
- `logs/` — run manifests/logs of the three searches and the verification logs.

## Sources

- [erdosproblems.com/672](https://www.erdosproblems.com/672)
- [erdosproblemaday.com/problem/672](https://erdosproblemaday.com/problem/672),
  [working report 672](https://erdosproblemaday.com/report/672)
- [FormalConjectures 672.lean](https://github.com/google-deepmind/formal-conjectures/blob/main/FormalConjectures/ErdosProblems/672.lean)
- P. Erdős, P. Selfridge, *The product of consecutive integers is never a
  power*, Illinois J. Math. 19 (1975).
- K. Győry, L. Hajdu, Á. Pintér, *Perfect powers from products of consecutive
  terms in arithmetic progression*, Compositio Math. 145 (2009), doi 10.1112/S0010437X09004114.
- M. Bennett, N. Bruin, K. Győry, L. Hajdu, *Powers from products of
  consecutive terms in arithmetic progression*, J. Number Theory (2006).
- M. Bennett, S. Siksek, *A conjecture of Erdős, supersingular primes and
  short character sums*, Annals of Math. 191 (2020), doi 10.4007/annals.2020.191.2.2.
- L. Hajdu, T. Tengely, R. Tijdeman, *Cubes in products of terms in arithmetic
  progression*, Publ. Math. Debrecen (2009).
- L. Hajdu, B. Kovács, *Almost fifth powers in arithmetic progression*,
  J. Number Theory (2011).
- This repository: https://github.com/TheAlex9817/erdos-mining/tree/master/erdos/672
