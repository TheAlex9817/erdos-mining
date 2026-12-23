# Erdős #458: exact verification of the lcm inequality for every prime gap below 2^64

**Verdict (2026-12-23). PARTIAL.** This is an exact computation, not a proof of
the conjecture: it verifies the inequality for every `k` with `p_{k+1} < 2^64`
(every prime gap below 2^64) and finds that exactly five prime gaps below 2^64
contain two prime powers; in all five the gap product is below the lower prime.
The general statement remains open.

## The problem

[erdosproblems.com/458](https://www.erdosproblems.com/458), verbatim:

> Let $[1,\ldots,n]$ denote the least common multiple of $\{1,\ldots,n\}$. Is it
> true that, for all $k\geq 1$, $[1,\ldots,p_{k+1}-1]< p_k[1,\ldots,p_k]$?

The Formal Conjectures statement
(`FormalConjectures/ErdosProblems/458.lean`, Google DeepMind, Apache-2.0):

```lean
theorem erdos_458 :
    ∀ k : ℕ, lcm_upto ((k + 1).nth Prime - 1)
     < k.nth Prime * lcm_upto (k.nth Prime)
```

(`k.nth Prime` is 0-indexed, so this is the same statement with $p_k$ the
$k$-th prime in 1-based notation.)

## Reduction used (evalation-transport identity)

Write $p = p_k$, $p' = p_{k+1}$, and

$$R_k := \frac{\operatorname{lcm}(1,\dots,p'-1)}{\operatorname{lcm}(1,\dots,p)} .$$

**Lemma 1 (valuation transport).** $R_k = \prod\{ q : q^a \in (p,p'),\ a\ge 2,\ q\ \text{prime}\}$, and the statement is $R_k < p$.

*Proof.* $\operatorname{lcm}(1,\dots,n) = \prod_{q\le n} q^{\lfloor \log_q n\rfloor}$.
The exponent of $q$ changes between $n = p$ and $n = p'-1$ exactly when some
power $q^a$ lies in $(p, p'-1]$. No prime lies strictly between consecutive
primes $p,p'$, and a prime power $q^a$ with $a \ge 2$ is never prime, so
$(p,p'-1]$ contains the same prime powers as $(p,p')$. Each such power raises
the exponent by one, contributing $q$. $\square$

**Lemma 2.** If the gap $(p_k,p_{k+1})$ contains at most one prime power, then
$R_k < p_k$.

*Proof.* If it contains $q^a$ ($a\ge 2$) then $q \le \sqrt{p_{k+1}-1}$; by
Bertrand $p_{k+1} < 2p_k \le p_k^2$ for $p_k \ge 2$, so $q < p_k$. If it
contains none, $R_k = 1$. The gap $(2,3)$ is empty. $\square$

So a counterexample needs a prime gap containing **two or more** prime powers.
Such gaps are extremely rare: exactly five occur below $2^{64}$.

**Lemma 3 (how close the ratio gets).** For a gap with one prime power,
$R_k/p_k \le \sqrt{p_{k+1}-1}/p_k < \sqrt{2/p_k} \le 2/3$ for $p_k \ge 5$
(attained at $(3,5)$, where $4 = 2^2$; the gap $(2,3)$ is empty). For gaps with
several prime powers the exact ratios are computed below; the largest is
$6/7$ at $(7,11)$, where $8 = 2^3$ and $9 = 3^2$.

## State of the art found by the prior-work search (2026-12-23)

* [erdosproblems.com/458](https://www.erdosproblems.com/458): no claimed proofs,
  recorded as open in the community database.
* [erdosproblemaday.com/problem/458](https://erdosproblemaday.com/problem/458):
  * A. MENAUGES, reader submission `dzpjue`, 2026-11-30, reviewed as PARTIAL:
    claims unconditionally for $p_k < 2^{64}$ (and $10^{30}$ conditionally on a
    prime-gap bound), finding the same five exceptional gaps. The code was
    **not supplied** ("available on request"); the site's review could only
    recompute below $3\cdot10^6$.
  * E. Villalobos Requena, submissions `ww3axp` (2026-12-17) and `ezns2w`
    (2026-12-19), reviewed as VERIFIED for finite ranges: Lean-kernel-checked
    $\#458$ and the hypothesis "at most two prime powers per gap" for
    $p_k \le 10^{14}$ in public CI, plus a density-zero theorem and conditional
    reductions; independent numerics to $10^{15}$.
  * The site's own write-up (2026-07-25): a proven structural "reciprocal
    exponent budget", a from-scratch scan through $10^7$, and a conditional
    result through $10^{20}$ that assumes the Prime Gap List project's
    distributed maximal-gap computation (unrefereed); the peer-reviewed
    gap data (Oliveira e Silva–Herzog–Pardi, Math. Comp. 83, 2014) reaches
    $4\cdot10^{18}$.

What this note adds: an **independent reproduction of the largest claimed
unconditional range, $2^{64}$, with published code**, an independent
line-by-line verifier for the full gap structure at $10^8$, the literal
statement checked from its definition at $10^6$, and controls. The Lean
verification to $10^{14}$ (Villalobos Requena) is kernel-checked but covers
a smaller range; the $2^{64}$ claim (MENAUGES) had no published code before.

## Method

`code/check458.c` (single file, C11, OpenMP):

1. Sieve of Eratosthenes (bit array over odd numbers) up to
   $\lfloor\sqrt N\rfloor$, $N = 2^{64}-59$ (the largest prime below $2^{64}$).
2. Enumerate every prime power $pp = q^a \le N$ with $q$ prime, $a \ge 2$:
   the squares $q^2$ stream from the sieve, the higher powers $q^a$ ($a\ge3$)
   into a small sorted array. Unique factorization guarantees the merged
   stream is strictly increasing with the base $q$ determined by $pp$.
3. Walk the merged stream in increasing order. For every two consecutive
   prime powers $(pp_i, pp_{i+1})$, search for a prime strictly between them
   by deterministic Miller–Rabin with the 7-base set
   $\{2, 325, 9375, 28178, 450775, 9780504, 1795265022\}$, proven for every
   $n < 2^{64}$. If none exists, the two prime powers share one prime gap.
4. Group chained pairs (no prime between $pp_i,pp_{i+1}$ and none between
   $pp_{i+1},pp_{i+2}$, …), reconstruct the enclosing prime gap
   $(p_k, p_{k+1})$, multiply the bases with early exit at $p_k$, and compare.

This avoids every external prime-gap input: no maximal-gap table is assumed,
so the range check is unconditional.

## Results

Log: `logs/check458_full_2pow64.log` (exact run output).

* $N = 18446744073709551557 = 2^{64}-59$, $\pi(\sqrt N) = 203280221$
  (matches the tabulated $\pi(2^{32})$).
* 203 481 219 prime powers, 203 481 023 consecutive pairs checked; the
  farthest search for a prime after a prime power was 738 (the maximal
  prime gap below $2^{64}$ is larger, but such gaps are searched from both
  ends, so this is only a work statistic).
* Exactly **five** gaps contain two prime powers (none contains three):

| gap $(p_k,p_{k+1})$ | prime powers | product $R_k$ | ratio $R_k/p_k$ |
| --- | --- | --- | --- |
| (7, 11) | $8=2^3$, $9=3^2$ | 6 | 0.857142857 |
| (23, 29) | $25=5^2$, $27=3^3$ | 15 | 0.652173913 |
| (113, 127) | $121=11^2$, $125=5^3$ | 55 | 0.486725664 |
| (2179, 2203) | $2187=3^7$, $2197=13^3$ | 39 | 0.017898118 |
| (32749, 32771) | $32761=181^2$, $32768=2^{15}$ | 362 | 0.011053773 |

* Maximum gap product ratio over all $k$: $6/7$ at $k=4$ (Lemma 3 covers the
  one-prime-power gaps, where the maximum is $2/3$ at $(3,5)$).
* Conclusion: $R_k < p_k$ for every $k$ with $p_{k+1} < 2^{64}$; hence

  > $\operatorname{lcm}(1,\dots,p_{k+1}-1) < p_k \operatorname{lcm}(1,\dots,p_k)$
  > for every $k$ with $p_{k+1} < 2^{64}$.

## Independent verification

`code/verify458.py` (pure Python, stdlib only, no shared code with the C):

* **Full ground truth at $10^8$** (`logs/verify_dump_1e8.log`): a complete
  sieve to $10^8$ (5 761 455 primes) is compared line by line with the C
  program's dump of every prime power in $[4,10^8]$: each `pp` is refactored,
  each base, previous prime and next prime is recomputed from the full prime
  list. Result: 1404 rows, 0 errors; the same five exceptional gaps.
* **Literal statement at $10^6$** (`logs/verify_literal_1e6.log`): the
  inequality is checked as written, from $\operatorname{lcm}(1,\dots,n)$
  computed with `math.gcd`, at every one of the 78 497 prime gaps; the exact
  quotients agree with the prime-power products (this is Lemma 1 checked
  against the definition), all inequalities hold, maximum quotient/prime
  $6/7$ at $(7,11)$.
* **Top range** (`logs/window_top.txt`, `logs/verify_window_top.log`): eight
  prime powers near $2^{64}$ (bases near $2^{32}$) are re-checked with an
  independent Miller–Rabin witness set $\{2,\dots,37\}$: base prime, `pp` a
  genuine power of it, previous/next prime prime, and every integer between
  them composite. 8 rows, 0 errors.
* **Controls** (`logs/controls.log`): planted failures (a gap with bases
  $[2,7,11]$ must fail, the real gaps $(7,11),(23,29),(113,127)$ must pass);
  the Python Miller–Rabin against the full sieve for every $n \le 10^6$; known
  values $\pi(10^6) = 78498$, $\pi(10^7) = 664579$; and
  $\operatorname{lcm}(1,\dots,n)$ equal to the product of prime-power bases for
  every $n \le 20000$.
* **End-to-end planted failure in the C program** (`logs/control_drop.log`):
  run with `--drop-primes 11,13`, which pretends 11 and 13 are composite, the
  checker must report `VERDICT FAIL` at the merged gap $(7,17)$; it does.

## Exact commands

```sh
cd 458/code
gcc -O3 -march=native -fopenmp -o check458 check458.c -lm
./check458                                   # full range, N = 2^64-59
./check458 100000000 --window 4 100000000      # dump for the verifier
./check458 1000000 --drop-primes 11,13        # planted-failure control
python3 verify458.py dump logs/dump_1e8.txt 100000000
python3 verify458.py literal 1000000
python3 verify458.py window logs/window_top.txt
python3 verify458.py controls
```

## Limits (what is not claimed)

* Not a proof of the conjecture for all $k$; only a finite range, however large.
* The range is $p_{k+1} < 2^{64}$; no extrapolation is attempted.
* $\pi(2^{64})$ was not recomputed: the program enumerates prime powers, not
  all primes. The count of primes below $2^{64}$ is a tabulated value, not
  verified here.
* The $10^{20}$ conditional statement of the site's write-up assumes an
  unrefereed distributed prime-gap computation; this work assumes no such
  input, and does not verify that one.
* The Lean verification to $10^{14}$ (Villalobos Requena) is a different
  kind of evidence (kernel-checked); this computation goes further but is
  not formalized.
* The computation is deterministic and reproducible, but it is one
  implementation plus one independent verifier at $10^8$, not a formally
  proven program.

## Environment

16-core x86-64 Linux, gcc 16.2.1, OpenMP, 14 GiB RAM. The full run used
279 MiB peak RSS, 4550 s of CPU in 1561 s of wall time (the machine was
heavily loaded by other jobs, about 291% average CPU). Run on 2026-12-23.
