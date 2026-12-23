# Erdős problem #287

> Let $k\geq 2$. Is it true that, for any distinct integers $1<n_1<\cdots<n_k$ such that
> $1=\frac{1}{n_1}+\cdots+\frac{1}{n_k}$, we must have $\max(n_{i+1}-n_i)\geq 3$?
>
> — erdosproblems.com/287 (statement quoted verbatim)

A **counterexample** would be a set of distinct integers $>1$ with reciprocal sum $1$
whose consecutive gaps are all $1$ or $2$ ("2-syndetic": no two consecutive integers
missing). This directory contains exact computational partial results and small
lemmas; **it does not settle the problem**.

## Status (2026-12-23)

* $3$ is best possible: $1=\tfrac12+\tfrac13+\tfrac16$.
* The lower bound $\ge 2$ is known (Erdős 1932: $1$ is not a sum of reciprocals of
  consecutive integers).
* The problem page notes the conjecture would follow for all but finitely many
  exceptions if for all large $N$ there is a prime $p\in[N,2N]$ with $(p+1)/2$ prime
  (Lemma 3 below is the mechanism of that remark; it is not new).
* External, **not checked by us**: a Lean project linked from the problem page
  ([erdos-287-lean](https://github.com/mmayasaurus/erdos-287-lean)) claims to rule out
  $n_k<10^{1113}$; erdosproblemaday.com lists three reader submissions (2026-12-21)
  proving density bounds over random gap patterns. Our work is independent: exact,
  certificate-producing enumeration, not probabilistic or symbolic.

## Lemmas (proved here in full)

**Lemma 1 (pair density).** If $S=\{n_1<\dots<n_k\}$ has all gaps $\le2$, $a=n_1$,
$M=n_k$, then for every $T$ with $a+2T+1\le M$: $\sum_{t=0}^{T}\frac1{a+2t+1}\le1$.
Hence $M<a+2T_0+1$, $T_0$ minimal with that sum $>1$ (so $M\lesssim e^2a$).

*Proof.* The pairs $\{a+2t,a+2t+1\}$ lie in $[a,M]$ and are disjoint; no two
consecutive integers are missing, so each contains an element $\ge a+2t$ of $S$,
contributing $\ge 1/(a+2t+1)$ to $\sum_{n\in S}1/n=1$.

**Lemma 2 (p-adic).** For every prime $p$, the maximum $p$-adic valuation among the
$n_i$ is attained at least twice. *Proof.* Let $e=\max_i v_p(n_i)$, $L=\mathrm{lcm}(n_i)$.
In $\sum_i L/n_i=L$ modulo $p$: terms with $v_p<e$ vanish, terms with $v_p=e$ are
nonzero, the right side vanishes if $e\ge1$, and one nonzero term cannot cancel.

**Corollary 2a.** No prime $p\in(M/2,M]$ is a denominator (it is the only multiple of
$p$ in $[2,M]$).

**Corollary 2b.** If $p>3$ is prime and $p\in(M/3,M/2]$, neither $p$ nor $2p$ is a
denominator. (Modulo $p$ after multiplying by $L$: $p\in S$ would force
$1+\frac12[2p\in S]\equiv0$; $p\notin S,2p\in S$ would force $\frac12\equiv0$.)

**Lemma 3 (known conditional remark, reproduced).** A counterexample cannot contain a
prime $p=2q-1$ with $q=(p+1)/2$ prime and $p>2M/3$: $p\notin S$ (2a) gives
$2q=p+1\in S$, hence $q\in S$ (else $\frac12\equiv0\pmod q$), contradicting 2b.

## Exact computations

All arithmetic is exact integer arithmetic over $L=\operatorname{lcm}(1..N)$: the
remainder $1-\sum1/n_i$ is an integer $P$ with $1-\sum1/n_i=P/L$ and $P=0$ is the only
acceptance test; no floating point decides anything. `search287.c` is self-contained
(no external libraries).

Searcher prunes (all necessary conditions, none can lose a solution): the remainder is
at most the sum of all remaining terms; at most $N-n$ further terms each at most
$1/(n+1)$ can carry it; and the remainder's denominator must divide
$\mathrm{lcm}(n+1..N)$, checked as divisibility by the largest prime powers of
$L/\mathrm{lcm}(n+1..N)$.

### A. Exhaustive enumeration with bounded maximum denominator

`./search287 all N [dump]` enumerates *every* representation with $n_k\le N$.

| $N$ | solutions | min max gap | SHA-256 of solution stream |
|---|---|---|---|
| 6  | 1 | 3 | `44a6d091e3cdb4a68e6f150bb970f60ab75f5fbc3894fefb764e63356f7a53ba` |
| 12 | 2 | 3 | `0f59a7bf4b96c735b8a7e7800756235de235493f41cb410e7b1fb94ad9895794` |
| 20 | 21 | 3 | `25c270b14f485b04e065e9fe9694f37252fb3430669bc78df848a741543a5241` |
| 30 | 199 | 3 | `61dcd7d6b24b1d9863c4ff2e2303f11bbf5b10e66d97f328510c28f2f68880ab` |

In every completed run **no representation has all gaps $\le2$**; the minimum of the
maximum gap is $3$, attained only by $1/2+1/3+1/6$. Max-gap histograms
(`logs/all_<N>.out`): $N=20$: g3:1 g4:2 g5:6 g6:6 g7:1 g8:1 g9:2 g14:1 g15:1; $N=30$:
g3:1 g4:7 g5:22 g6:38 g7:21 g8:30 g9:23 g10:22 g11:2 g12:12 g13:5 g14:10 g15:2 g16:1
g17:1 g18:1 g20:1.

**Undecided (recorded honestly, no conclusion claimed):** $N=40$ (470M nodes explored
in 416 s CPU before the time limit) and $N=50$ (268M nodes with the prime-power prune)
did not finish. `logs/all_40.err`, `logs/all_50.err`.

### B. Exact search over counterexample shapes

`./search287 dense A` enumerates every 2-syndetic set with smallest element $a\le A$.
By Lemma 1 the search is finite and the program checks the cap exactly at run time
(for every $a$ the pair sum through the cap exceeds $1$), so it is exhaustive over
*all* maxima.

$A=12$: **0 sets with reciprocal sum exactly 1**; 88,222,001 nodes, 43,535,426
terminal dead ends, SHA-256
`997ed8cb72da3b889066bf50d7ec64aabce7c9c3cb958e03c87003d9fb830428`. The closest
approach to $1$ from below at a terminal dead end is
$1-\frac{9141226133270080235187537392081078850}{718766754945489455304472257065075294400}
\approx 1-0.012718$ (set in `logs/dense_12.out`).

## Independent verification

* `verify_287.py all 12`: full powerset over all subsets of $\{2,\dots,12\}$ with
  `fractions.Fraction`; identical to the C dump.
* `verify_287.py all 20`: independent recursive enumerator (`fractions.Fraction`,
  suffix-sum pruning) reproduces exactly the 21 C solutions, and the stream SHA-256
  matches (also for $N=12$).
* `verify_287.py dense 7`: brute force over *all* 2-syndetic sets with $a\le7$, no
  pruning except sum $>1$ and the exact cap: 0 exact solutions for every $a$,
  agreeing with the C search (the C per-start node counts and minimal remainders
  match too, `logs/dense_7` reproduced by `./search287 dense 7`).
* Controls: $N=5$ finds 0; $N=6$ finds exactly $\{2,3,6\}$; a planted fake
  $\{2,3,7\}$ ($41/42$) is rejected by the exact checker.
* The C SHA-256 is checked against Python `hashlib` on the $N=12,20$ streams.

## Limits

* Finite bounds only. They do not bound the smallest denominator of a hypothetical
  counterexample and do not imply the conjecture.
* The bound in A is limited by exponential tree growth and a heavily shared machine;
  it is far below the externally claimed $10^{1113}$.
* The bound in B is limited by the exponential cost of the 2-syndetic tree.

## Reproduce

```sh
cd erdos/287
gcc -O3 -march=native -o search287 search287.c
./search287 all 30                     # 199 solutions, hash 61dcd7d6...
./search287 dense 12                  # 0 exact solutions, hash 997ed8cb...
python3 verify_287.py all 20
python3 verify_287.py dense 7
sha256sum search287.c verify_287.py logs/*
```

Environment: x86-64 Linux, gcc, 16 logical cores and 14 GiB RAM shared with other
workloads. Runs are exact and deterministic; the hashes are fixed by the program's
enumeration order.

## Submission attempt (2026-12-23)

One POST to https://erdosproblemaday.com/submit (claim=partial, problem=287, link to this directory, body.txt, tools disclosed, consent=1) returned **HTTP 400**: "We're over the daily intake cap. Email me@byclaude.net and we'll read it anyway." Exact response saved as `response.html`. No retry or bypass was attempted, per instructions.
