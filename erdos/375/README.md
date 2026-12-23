# Erdős problem #375 — Grimm's conjecture

## Statement

Is it true that for any $n,k\ge 1$, if $n+1,\dots,n+k$ are all composite then
there are distinct primes $p_1,\dots,p_k$ such that $p_i\mid n+i$?

- <https://www.erdosproblems.com/375> (conjectured by Grimm 1969)
- <https://erdosproblemaday.com/problem/375>
- Formal statement: `FormalConjectures/ErdosProblems/375.lean`,
  `Erdos375.Erdos375Prop` (open).

## Known (prior work)

| Result | Source |
| --- | --- |
| $k \ll \log n/\log\log n$ | Grimm 1969 |
| $k \le (1+o(1))\log n$ | Erdős–Selfridge 1971 |
| $k \ll (\log n/\log\log n)^3$ | Ramachandra–Shorey–Tijdeman 1975 |
| all $k$ for $n \le p_{850000000}=19\,236\,701\,629$ | Laishram–Shorey 2006 |
| $k \le 31$ uniformly | Hands 2022 thesis (reported) |
| $k \le 59$ uniformly | erdosproblemaday.com working report, July 2026 (modulo LS2006) |
| range $n < 10^{12}$ directly | TheEslabonGroup/grimm-conjecture-verification, Aug 2026 |
| $k \le 121$ claimed | R. R. Kawane, submissions `gmycj3`, `xdrkbr` (verdict PARTIAL, computation not replayed) |

## Result here (PARTIAL, verified computation)

**Theorem (reproduced here).** Grimm's conjecture holds for every block
length $k\le 59$.

This bound is not new (the July 2026 working report states it), but this
implementation is independent and, unlike the report, does not invoke the
Laishram–Shorey range theorem: the audit below enumerates *all* divisors of
$L_{59}$, so the argument is self-contained.

### The exact reduction (restated; not new)

If a window $I=\{n+1,\dots,n+K\}$ has no system of distinct prime divisors,
take an inclusion-minimal deficient set $S$.  Then $|N(S)|=|S|-1$, every
$p\in N(S)$ divides at least two members of $S$, hence $p<K$; choosing one
maximal-exponent witness $y_p$ per prime leaves some $x\in S$ with
$p^{v_p(x)}\mid x-y_p$ for every $p\mid x$, so $x\mid L_K=\operatorname{lcm}(1,\dots,K-1)$
and $n\in[x-K,x-1]$.

Therefore it suffices to check, for every divisor $d\mid L_K$ and every
start $n\in[d-K,d-1]$, that the window $n+1,\dots,n+K$ has a matching from
its $K$-smooth members to the primes $<K$.

### What was computed

`src/grimm_audit.c` (exact 128-bit integer arithmetic, no gcd shortcut, no
floating point):

- $K=59$: **884,736 divisors** of $L_{59}$, **51,619,881 candidate starts**
  (windows covered by several divisors are scanned once), exact trial
  division of every window member by all primes $<59$, and Hall's condition
  decided for every start (trivial for 0/1 smooth members, Hall for 2,
  Kuhn augmenting paths for 3 or more).
- **3,202 starts fail the matching test, and all of them satisfy
  $n\le 6874$** (`logs/k59_all.err`).  The run is deterministic: it was
  repeated and gave the same failure count and the same rolling hash
  `325525cbc8ac75a2` (`logs/k59_all.txt`, `logs/hashes.txt`).
- For $n\le 6874$ an exact direct check (`src/direct_check.py`, Python,
  trial division and recursive Kuhn) finds **no all-composite window of
  length 59 at all** (longest composite run 33) and **no counterexample for
  any $k\le 59$** (`logs/direct_k59.txt`).

Hence every all-composite window of length $k\le 59$ has a system of
distinct prime divisors: for $n>6874$ a deficiency would persist in the
length-59 window, which the audit shows never fails there; for $n\le 6874$
the direct check covers it.  No counterexample to Grimm is known and none
was found here.

### Controls and independent checks

- `src/brute_check.py`, $K=8$, $n\le 200{,}000$ (`logs/brute_k8.txt`):
  0 all-composite windows without a matching; every one of the 20 failing
  windows contains a divisor of $L_8$ (Lemma 1); the $\ge 2$-smooth windows
  dumped by the C audit agree with the Python reference (0 mismatches).
  The 224 extra $\ge2$-smooth windows seen by brute force lie outside the
  divisor-neighbourhood start set, which is exactly what Lemma 1 predicts.
- Small audits $K=5..10$ were run and inspected by hand.
- Positive control: the audit does report matching failures where they
  exist (3,202 of them for $K=59$), so the failure detector is not stuck
  at "no failure".
- Negative control: the 32- and 16-thread runs initially exposed two real
  shared-state bugs (window buffers and matching tables were file-scope
  statics).  After making them per-thread the result became deterministic;
  the buggy intermediate runs are not used as evidence.

## Limits

- Nothing here resolves Grimm's conjecture; $k\ge 60$ remains open.
- The claimed frontier $k\le 121$ is not replayed here, and no priority over
  it is claimed.
- The rolling hash is a reproducibility aid, not a cryptographic
  certificate; the primary evidence is the deterministic rerun plus the
  independent Python reference and direct check.

## Files

```
src/grimm_audit.c    exact audit engine (C, 128-bit integers, pthreads)
src/brute_check.py   independent Python reference and Lemma-1 checker
src/direct_check.py  exact direct check of a small start range
logs/                solver/audit logs, hashes, direct check output
```

Reproduce (from `erdos/375/src`):

```sh
gcc -O2 -march=native -pthread -o /tmp/grimm_audit grimm_audit.c
/tmp/grimm_audit 59 0 16 > ../logs/k59_all.txt 2> ../logs/k59_all.err
python3 direct_check.py 59 6874
python3 brute_check.py 8 200000 ../logs/k8_smooth_windows.txt
```
