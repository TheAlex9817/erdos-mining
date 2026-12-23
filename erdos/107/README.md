# Erdős problem #107 — the Happy Ending problem

**Prize:** $500 (Erdős offered $500 for a proof, $100 for a disproof; Graham
offered $1000 for a proof). **Status:** open.

## Statement

Let $f(n)$ be the least $N$ such that any $N$ points in the plane, no three on
a line, contain $n$ points that are the vertices of a convex $n$-gon.  Prove
that $f(n)=2^{n-2}+1$.

- Community database: <https://www.erdosproblems.com/107>
- Tracker page: <https://erdosproblemaday.com/problem/107>
- Formal statement: `FormalConjectures/ErdosProblems/107.lean`
  (`Erdos107.erdos_107 : ∀ n ≥ 3, f n = 2^(n-2)+1`), from
  <https://github.com/google-deepmind/formal-conjectures>.

## Known values and bounds (prior work)

| Fact | Source |
| --- | --- |
| $f(3)=3$, $f(4)=5$ (Klein/E. Klein, 1931) | classical |
| $f(5)=9$ (Turán–Makai, published 1935/1960) | classical |
| $f(6)=17$ (Szekeres–Peters 2006, computer) | DOI 10.1017/S144618110000300X |
| Lower bound $f(n) \ge 2^{n-2}+1$ | Erdős–Szekeres 1935/60–61 |
| Upper bound $\binom{2n-4}{n-2}+1$ | Erdős–Szekeres 1935 |
| $f(n) \le 2^{(1+o(1))n}$ | Suk 2017, arXiv:1604.08657 |
| $f(n) \le 2^{n+O(\sqrt{n\log n})}$ | Holmsen–Mojarrad–Pach–Tardos 2020, arXiv:1710.11415 |
| $N(n,4,n)=\sum_{r=0}^2\binom{n-2}{r}$ (no 4-cap, no n-cup) | Baek, EJC 124 (2025), arXiv:2206.04260 |
| SAT encodings for the 33-point case | Dumitru, arXiv:2512.24061 |
| Working report on the signotope relaxation at $N=33$ | <https://erdosproblemaday.com/report/107> |

The first open case is $n=7$: the construction gives $f(7)\ge 33$, and whether
$f(7)=33$ is open.

## What this directory contains

Rigorous, machine-checkable computations in the **x-sorted signotope
relaxation**, a sound over-approximation of point sets:

- `src/erdos107.py` — CNF encoder (signotope four-point condition, exact 4-set
  convexity reification, no-convex-$k$-gon clauses, optional cap/cup clauses).
- `src/check_model.py` — independent semantic validator for SAT models.
- `src/eval_points.py` — positive control: a real point set must be accepted.
- `src/points107.py` — exact integer geometry and the $2^{k-2}$ lower-bound
  construction.
- `src/selftest.py` — exact self-tests (signotope counts, convexity criterion,
  the construction, the encoding).
- `cnf/` — generated CNFs (small instances).
- `certs/` — DRAT/LRAT UNSAT certificates with their verification logs.
- `logs/` — solver and verification logs.

## The relaxation, precisely

Labels $0,\dots,N-1$ are sorted by increasing $x$-coordinate.  For every triple
$a<b<c$ let $o(a,b,c)=\operatorname{sign}\det[p_b-p_a,\,p_c-p_a]$.  A
**signotope** is an assignment $o:\binom{[N]}{3}\to\{\pm1\}$ such that for every
$a<b<c<d$ the sequence
$o(a,b,c),o(a,b,d),o(a,c,d),o(b,c,d)$ changes sign at most once.

Every real point set with distinct $x$-coordinates gives a signotope after
$x$-sorting (the four-point condition is a standard necessary condition), so
the class of signotopes contains all point sets.

For $a<b<c<d$ define the 4-set to be **convex** iff
$o(a,b,c)=o(a,b,d)$ and $o(a,c,d)=o(b,c,d)$.  For real points this is exactly
the usual convex-position test for a quadruple (checked exhaustively against an
exact hull test in `selftest.py`).  A set of $k$ points is in convex position
iff all of its 4-subsets are.  Hence the CNF clause "some 4-subset of this
$k$-set is not convex" is implied by every real $k$-set that is not in convex
position, and UNSAT of the CNF proves that every $N$-point general-position set
contains a convex $n$-gon, i.e. $f(n)\le N$.

SAT of the CNF proves nothing about points: signotopes need not be realizable.

## Honest limits

- The signotope class is strictly larger than the class of realizable order
  types (there are 908 signotopes but only 16 order types on 6 elements).
- UNSAT in this class is a valid geometric upper bound; SAT is not a
  counterexample and is not evidence against the conjecture.

## Results

Convention: `S(n)` is the least `N` such that every x-sorted signotope on `N`
labels contains an all-convex `n`-subset (so `S(n) <= f(n)`).  `N(n,a,b)` is
the maximum size of a signotope with no convex `n`-set, no `a`-cap and no
`b`-cup.

All UNSAT rows are certified: CaDiCaL 3.1.1 proof → `drat-trim` (`s VERIFIED`)
→ LRAT → `cake_lpr` (`s VERIFIED UNSAT`).  All SAT rows are independently
validated by `src/check_model.py` (every clause literally, plus a direct
subset scan).

| Instance | Status | Consequence |
| --- | --- | --- |
| `N=8, k=5` | SAT | `S(5) >= 9` |
| `N=9, k=5` | UNSAT (certified) | `S(5) <= 9`, so `S(5) = f(5) = 9` |
| `N=16, k=6` | SAT | `S(6) >= 17` |
| `N=17, k=6` | open in this session (bounded solver runs) | would give `S(6) <= 17` |
| `N=16, no 4-cap, no 7-cup, k=7` | SAT | `N(7,4,7) >= 16` |
| `N=17, no 4-cap, no 7-cup, k=7` | UNSAT (certified) | `N(7,4,7) <= 16`, matching Baek's sharp value |
| canonical 32-point ES configuration + 1 point | UNSAT (certified) | that extremal signotope does not extend to 33 |
| 31-point restriction + 1 point | SAT (validated) | positive control for the extension encoding |
| `N=33, k=7` (full relaxation) | open in this session | UNSAT would prove `f(7) = 33` |

Lower-bound witness: the $2^{k-2}$-point integer construction is generated
from scratch (`src/points107.py`) and checked exactly.  For `k=7` it is 32
points, verified in general position, with largest convex subset 6 by the
dynamic programme and by an exhaustive scan of all `C(32,7)=3 365 856`
7-subsets.  For `k=8` (64 points) the DP gives 7.  For `k=4,5,6` the DP and
the exhaustive scan agree.

Self-tests (`src/selftest.py`, all passing): signotope counts on 4,5,6
elements are 8, 62, 908; the 4-set convexity criterion agrees with an exact
hull test on 2 222 real quadruples; the construction is verified for
`k=4..8`; the 32-point signotope has no all-convex 7-subset; encoder
variable and clause counts match the closed formulas; and the small
signotope decisions `f(4)=5`, `f(5)>6` are reproduced by brute force.

### The 33-point probe

`cnf/n33_k7.cnf` (46 376 variables, 4 926 769 clauses, SHA-256 in
`logs/n33_k7.sha256`) was generated in 57 s.  CaDiCaL was run for a bounded
time as a probe; the log is `logs/n33_k7.probe1.log`.  No conclusion is drawn
from an unfinished run.  The instance is a sound one-sided relaxation: UNSAT
would prove `f(7) <= 33`, SAT would only exhibit a possibly non-realizable
signotope.

## Reproduction

All commands are run from `erdos/107`.  Solver/checker binaries are the
vendored tools in `erdos/tools/bin` (CaDiCaL 3.1.1, drat-trim, cake_lpr).

```sh
cd src
python3 selftest.py
python3 erdos107.py --n 9 --k 5 --out ../cnf/n9_k5.cnf
cd ..
tools/sat.sh certify cnf/n9_k5.cnf certs/n9_k5     # from erdos/: ../tools/sat.sh
```
