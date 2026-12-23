# Erdős #677 (block LCMs): exact bounded non-collision certificates

**Verdict, 2026-12-23 (UTC). PARTIAL.** This is an exact, independently
verified finite computation for Erdős problem #677. It is **not** a solution:
no counterexample was found, but nothing here proves the statement for all
`n` or all `k`, and no novelty is claimed. See *Scope and limits*.

## The problem

[erdosproblems.com/677](https://www.erdosproblems.com/677), verbatim:

> Let $M(n,k)=[n+1,\ldots,n+k]$ be the least common multiple of
> $\{n+1,\ldots,n+k\}$.
>
> Is it true that for all $m\geq n+k$
> \[M(n,k) \neq M(m,k)?\]

The page also records:

- Thue–Siegel implies that for fixed $k$ there are only finitely many
  $m,n$ with $m\ge n+k$ and $M(n,k)=M(m,k)$.
- The general question $M(n,k)=M(m,l)$ with $m\ge n+k$, $l>1$; Erdős expected
  very few solutions and none when $l\ge k$. The only ones Erdős knew were
  $M(4,3)=M(13,2)$ and $M(3,4)=M(19,2)$.
- A stronger conjecture in [Er79d]: aside from finitely many exceptions, for
  $k>2$ and $m\ge n+k$ the products $\prod_{i\le k}(n+i)$ and
  $\prod_{i\le k}(m+i)$ cannot have the same set of prime factors.
- References [Er79], [Er79d], [ErGr80], and Guy's problem B35.

$M(n,k)$ is the array [OEIS A399050](https://oeis.org/A399050)$(n+1,k-1)$.

## Prior work (external; none of this is mine)

Everything below is recorded as data with its date and link. I make no
correctness judgment about other authors' work and claim no priority. Many
independent submissions exist.

- **The problem page and forum** (8 archived comments):
  [erdosproblems.com/677](https://www.erdosproblems.com/677),
  [forum/discuss/677](https://www.erdosproblems.com/forum/discuss/677). The
  forum comment of qrdl (2026-04-02) lists extra examples
  $M(8,4)=M(43,2)=1980$, $M(153,3)=M(1363,2)=1861860$ and the padded repeats
  $M(0,7)=M(1,6)=M(2,5)=M(3,4)=M(19,2)=420$.
- **The day write-up** (LIVE, 2026-07-24, later updated):
  [erdosproblemaday.com/day/677-lcm-bridge](https://erdosproblemaday.com/day/677-lcm-bridge).
  It reports: $k=2$ is trivial; $k=3$ is fully classified (only the
  overlapping pair $(2,3)$) and $k=4$ too (only $(1,2)$); the boundary case
  $m=n+k$ is impossible for every $k$, crediting Danesh and Bianchetti
  (IJMTT 72(9), September 2026), who also show that any counterexample has
  $m>5k$; the $k=6$ overlapping case is exactly $(3,4),(5,6),(13,15)$;
  $k=5$ and $k=6$ are reduced to curves and remain open; its own search found
  no disjoint pair at length five up to $10^7$; and Kawane's complete
  two-term lists ($l=2$): $k=3$: $(4,13),(153,1363)$; $k=4$: $(3,19),(8,43)$;
  $k=6$: $(1,19)$ ([Zenodo, 2026-12-04](https://doi.org/10.5281/zenodo.24816687)).
- **[k4its1t/erdos-677-length-five](https://github.com/k4its1t/erdos-677-length-five)**:
  complete overlapping lists at lengths five and six; every disjoint pair at
  length seven excluded for the later start $m\le 10^{5{,}000{,}000}$ and at
  length eight for $m\le 10^{1000}$; general-$k$ structure results. The
  global length-seven/eight cases and the unrestricted conjecture are open
  there.
- **[MaxwellLaw/erdos-677-research](https://github.com/MaxwellLaw/erdos-677-research)**:
  a $k=6$ non-collision theorem with exact certificates and a partial Lean
  formalization (no complete Lean $k=6$ endpoint); the all-length problem is
  stated as unresolved.
- **Saved prior-work search, 2026-12-23T19:22Z** (`prior_work/677.md`,
  `prior_work/677.json`), which also surfaced: Palomar registry entry
  PALOMAR-2026-11-29-000011 (partial LCM collision exclusions, 2026-11-29);
  six Zenodo deposits (2026-12-04 … 2026-12-17) on length six, uniform
  effective finiteness, phase-plane exclusions, partial results at $k=5,7$,
  and Lean boundary-case formalizations; and 34
  erdosproblemaday.com submissions between 2026-11-30 and 2026-12-21 whose
  status labels (VERIFIED, PARTIAL, UNVERIFIED, …) are that site's, recorded
  here as data.
- **Not checked:** GitHub pull-request, repository and code search (they
  timed out in the saved search, and `gh` authentication is unavailable in
  this environment), and general web search (not configured). The list above
  may be incomplete; absence of a citation is not evidence of absence.

## What is verified here

Every number below is an exact integer result of the programs in `code/`.
"Disjoint pairs" means pairs with $m\ge n+k$.

### 1. Same-length scans

`certificates/samek_k*_N*.txt`. For every $k$ and every
$0\le n\le N$ the exact exponent vector of $M(n,k)$ was computed; the table
counts all pairs $n<m\le N$ with $M(n,k)=M(m,k)$.

| k | N | equal classes | equal pairs | max distance | disjoint pairs |
|---|---|---|---|---|---|
| 5 | 100000000 | 4 | 4 | 1 | **0** |
| 6 | 100000000 | 3 | 3 | 2 | **0** |
| 7 | 100000000 | 7 | 7 | 1 | **0** |
| 8 | 100000000 | 5 | 7 | 2 | **0** |
| 9 | 100000000 | 9 | 11 | 2 | **0** |
| 10 | 100000000 | 10 | 14 | 3 | **0** |
| 11 | 100000000 | 16 | 25 | 3 | **0** |
| 12 | 100000000 | 18 | 25 | 3 | **0** |
| 13 | 100000000 | 25 | 34 | 3 | **0** |
| 14 | 100000000 | 24 | 33 | 3 | **0** |
| 15 | 100000000 | 24 | 31 | 3 | **0** |
| 16 | 100000000 | 23 | 30 | 3 | **0** |
| 17 | 10000000 | 43 | 55 | 3 | **0** |
| 18 | 10000000 | 39 | 57 | 4 | **0** |
| 19 | 10000000 | 61 | 82 | 4 | **0** |
| 20 | 10000000 | 55 | 79 | 4 | **0** |
| 21 | 10000000 | 54 | 82 | 4 | **0** |
| 22 | 10000000 | 67 | 92 | 4 | **0** |
| 23 | 10000000 | 83 | 112 | 4 | **0** |
| 24 | 10000000 | 87 | 115 | 4 | **0** |
| 25 | 10000000 | 95 | 125 | 4 | **0** |
| 26 | 10000000 | 109 | 142 | 4 | **0** |
| 27 | 10000000 | 105 | 141 | 4 | **0** |
| 28 | 10000000 | 119 | 164 | 5 | **0** |
| 29 | 10000000 | 154 | 211 | 5 | **0** |
| 30 | 10000000 | 214 | 275 | 5 | **0** |
| 31 | 10000000 | 206 | 276 | 5 | **0** |
| 32 | 10000000 | 194 | 259 | 5 | **0** |
| 33 | 10000000 | 240 | 309 | 5 | **0** |
| 34 | 10000000 | 250 | 318 | 5 | **0** |
| 35 | 10000000 | 235 | 300 | 5 | **0** |
| 36 | 10000000 | 287 | 362 | 5 | **0** |
| 37 | 10000000 | 303 | 388 | 5 | **0** |
| 38 | 10000000 | 322 | 405 | 5 | **0** |
| 39 | 10000000 | 327 | 423 | 5 | **0** |
| 40 | 10000000 | 367 | 461 | 5 | **0** |

Total: 36 scans, **1,550,000,047 window evaluations**, zero disjoint pairs.
In every scan the largest distance between equal values is at most 5, far
below $k$: every collision found is overlapping.

### 2. Overlapping collision lists (positive controls)

Complete lists in the scanned range. For $k=5$:

| n | M(n,5) |
|---|---|
| 0, 1 | 60 = 2²·3·5 |
| 4, 5 | 2520 = 2³·3²·5·7 |
| 9, 10 | 60060 = 2²·3·5·7·11·13 |
| 14, 15 | 232560 = 2⁴·3²·5·17·19 |

For $k=6$: $(3,4)$ with 2520, $(5,6)$ with 27720, $(13,15)$ with 1627920.

These are exactly the four and three pairs listed by the published complete
classifications at lengths five and six (external control, not my result).

### 3. Cross-length search

`certificates/cross_K12_N10000000.txt`: all $2\le k\le 12$ and
$0\le n\le 10^7$. 333 equal-value classes, 950 equal pairs, and exactly
**7 disjoint solutions** $M(n,k)=M(m,l)$, $m\ge n+k$, all with $l<k$
(necessarily $l=2$):

| n | k | m | l | common value |
|---|---|---|---|---|
| 4 | 3 | 13 | 2 | 210 |
| 3 | 4 | 19 | 2 | 420 |
| 8 | 4 | 43 | 2 | 1980 |
| 153 | 3 | 1363 | 2 | 1861860 |
| 0 | 7 | 19 | 2 | 420 |
| 1 | 6 | 19 | 2 | 420 |
| 2 | 5 | 19 | 2 | 420 |

No disjoint solution with $l\ge k$ was found (0 of the 7), consistent with
Erdős's expectation. All seven are already in the literature (previous
section); no new solution was found.

## Method: why the bounded result is exact

For a window define the exponent vector $E(n,k)$ by
$E_p=\max_{1\le i\le k} v_p(n+i)$, so $M(n,k)=\prod_p p^{E_p}$. Then
$M(n,k)=M(m,k)$ **iff** $E(n,k)=E(m,k)$.

1. A smallest-prime-factor sieve (exact trial data) factors every window
   element. $E(n,k)$ is accumulated in a small table keyed by prime, keeping
   the maximum exponent (the sieve and all arithmetic are 32/64-bit integer
   operations; there is no floating point anywhere).
2. A 64-bit fingerprint $h$ is a fixed commutative combination of the
   $(p,E_p)$ pairs. Equal vectors always give equal $h$.
3. Entries $(h,n)$ are sorted and every maximal group of equal $h$ is
   re-factored and compared as an exact vector, then grouped into classes.

Because step 3 compares every member of every fingerprint group exactly, the
reported class list is **complete**: a fingerprint collision can only add
work, never hide an equality. No probabilistic or heuristic assumption is
used. Per-chunk SHA-256 digests of the raw $(n,h)$ stream are stored in the
certificates for log integrity (they are not part of the exactness argument).

Cross-length mode is the same procedure over all $(n,k)$ pairs with
$k\le K$, grouping by $h$ and resolving each group exactly.

## Independent verification

`code/verify677.py` shares no code and no algorithm with the scanner: it uses
`math.lcm` on exact Python big integers for the values, trial division for
factorization, and its own implementation of the fingerprint from the written
specification. It checks:

- **Complete hash-free census.** For $k=5..16$ and $0\le n\le 200000$, and
  for $k=17..40$ and $0\le n\le 50000$, every $M(n,k)$ was recomputed
  directly and the resulting collision classes equal the C++ classes
  restricted to that range, class for class.
- **Every full-range class.** Each class in every certificate (up to
  $n=10^8$) was recomputed with big integers: all members equal, the exponent
  vector correct, and no member pair disjoint.
- **Fingerprints.** 400 pseudo-random probes over $k=5..40$,
  $n\le 10^8$: fingerprint and vector reproduced independently
  (`logs/probe.txt`, `logs/verify_probe.log`).
- **Cross census.** For $n,m\le 3000$, $k,l\le 12$: the complete independent
  list of disjoint solutions equals the certificate's, and every
  full-range class was recomputed exactly.
- **External controls.** The known length-5 and length-6 lists, Kawane's
  $l=2$ lists, the padded 420 family, Erdős's two examples and the OEIS
  A399050 values are all reproduced.

Result: all checks PASS (`logs/verify_*.log`).

## Scope and limits

- **Finite ranges only.** The statement is verified for same-length pairs
  with both starts $\le N$ for the $(k,N)$ pairs in the table, and for
  cross-length pairs with $k,l\le 12$ and both starts $\le 10^7$. Nothing is
  proved for all $n$, and nothing is proved for $k>40$ (same-length) or
  lengths above 12 (cross-length).
- **No counterexample was found; that is not a proof.** The general problem
  remains open.
- **No novelty claim.** The $k=5,6,7,8$ cases have much stronger published
  treatments (see *Prior work*). The ranges $k=9..16$ at $10^8$ and
  $k=17..40$ at $10^7$ are bounded computational checks; I found no earlier
  exhaustive search at those exact ranges in the sources checked on
  2026-12-23, which is not evidence that none exists.
- **Prior work may be incomplete** here: GitHub PR/repository/code search and
  general web search were not available (see *Prior work*). No
  correctness judgment of any other author's work is made.
- **No Lean**, no formal proof, no floating point.
- The SHA-256 chunk digests are integrity aids, not semantic certificates.
- Machine: 16 cores, 14 GB RAM, Linux, g++ 16.2.1, Python 3.15.2. Scan time
  about 16 minutes in total, verification about 2.5 minutes.

## Reproduce

```sh
./run_all.sh            # rebuilds, reruns every scan and every verifier
```

Individual steps are listed in `run_all.sh`. The scanner needs `g++`
(C++17, `-pthread`); the verifier needs only the Python standard library.

## Files

```
README.md          this document
body.txt           short summary
links.txt          source links
run_all.sh         full reproduction
hashes.txt         SHA-256 of every committed artifact
code/scan677.cpp   exact C++ scanner (same-k, cross-length, probe, selftest)
code/verify677.py  independent Python big-integer verifier
certificates/      samek_k*_N*.txt (classes, summary, chunk digests),
                   cross_K12_N10000000.txt
logs/              scan logs, probe stream, verifier logs
prior_work/        saved prior-work search (677.md, 677.json)
```

Code, certificates, logs and hashes:
https://github.com/TheAlex9817/erdos-mining/tree/master/erdos/677
