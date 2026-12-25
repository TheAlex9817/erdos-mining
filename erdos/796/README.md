# Erdős #796 / OEIS A401834 — exact extension to n=75 and verified lower bounds to n=500

## The mathematical object

`a(n)` = OEIS [A401834](https://oeis.org/A401834) = `g_3(n)` in
[Erdős Problem #796](https://www.erdosproblems.com/796): the largest size of a
subset `A ⊆ {1,...,n}` such that every integer `m` has **at most two**
representations `m = a1*a2` with `a1 < a2` and `a1, a2 ∈ A` (equivalently,
fewer than 3 representations).  Products `m` can be as large as `n(n-1)`; the
quotient `m ≤ n` is not assumed.

The published OEIS data has 65 terms ending `a(65) = 50`.  This package adds
the **ten new exact values `n = 66..75`**, each with an explicit extremal set,
and gives **independently validated lower-bound witnesses for every
`n = 76..500`** (not exact values).

## Exact results (new terms, solver-trusted optimality)

| n | 66 | 67 | 68 | 69 | 70 | 71 | 72 | 73 | 74 | 75 |
|---|---|---|---|---|---|---|---|---|---|---|
| a(n) | 50 | 51 | 51 | 52 | 53 | 54 | 54 | 55 | 56 | 57 |

Explicit extremal sets `A_n = {1,...,n} \ E_n` are in
`results/exact_values.json`.  For example at n=75 the solver gives
`E_75 = [4,6,10,12,14,15,16,18,22,24,26,28,30,36,40,45,63,66]` and
`A_75` has size 57.

**Optimality status.**  Each exact value was obtained by a MaxSAT encoding
(one Boolean variable per integer, hard clauses = the 6-sets that are the union
of three distinct factor pairs of a common product, soft unit clauses costing
1 per excluded integer) solved to optimality by PySAT RC2 + CaDiCaL 1.95,
single-threaded.  The value is **solver-trusted optimal**, not accompanied by
an independently checkable proof tree.  The accompanying sets `A_n` are
independently verified by direct representation counting in `verify.py`.

The exact sweep stopped at n=75: n=76 exceeded the 15 s per-n solver budget
in the sweep, and n=100 was not settled by full-enumeration solvers within
120 s.  Hence `n=76..500` below are only **lower bounds**.

## Lower bounds for n = 76..500 (explicit valid sets, not exact)

`results/lower_bounds.json` contains a sorted subset `A_n ⊆ {1,...,n}` for
every `n = 76..500`.  Every set is checked directly to have at most two
representations for every product.  Selected sizes:

| n | 76 | 100 | 150 | 200 | 300 | 400 | 500 |
|---|---|---|---|---|---|---|---|
| verified lower bound for a(n) | 55 | 71 | 102 | 128 | 186 | 244 | 296 |

They were produced by a greedy hitting-set construction on the 6-set clauses
(choose the element covering most uncovered clauses, prune redundant choices)
at checkpoints n=100,200,300,400,500, direct greedy for n=76..160, and
truncation of checkpoint witnesses.  These prove only `a(n) ≥ listed size`.

## Verification

`verify.py` (Python standard library only, independent of the MaxSAT solver):

1. Checks the 65-term OEIS baseline (a(65)=50) for monotone 0/1 steps and the
   prime formula `a(p)=a(p-1)+1`.
2. Recomputes, from the raw definition `m=a1*a2`, all representations for
   every exact witness `n=65..75`; confirms sizes, sorted subsets and steps.
3. Checks exhaustive brute-force values for `n=1..22` against OEIS.
4. Checks all 425 lower-bound witnesses `n=76..500` directly.
5. Rejects negative controls: `{1..12}`, duplicate elements, out-of-range
   element, and an exact witness plus an excluded element that creates a
   violation.

Independent exhaustive enumeration for `n=1..22` is implemented in
`code/brute_force.c`; it enumerates all `2^n` subsets using forbidden 6-sets
derived directly from factor pairs.  Results are in
`results/brute_force_values.json` and `logs/brute_force.log`.

## Files

- `README.md`, `body.txt` — report.
- `code/` — exact RC2 solver/sweep, greedy lower-bound construction, C brute
  force.
- `logs/` — commands and observed outputs, including source/frontier check.
- `results/` — `exact_values.json`, `lower_bounds.json`,
  `brute_force_values.json`, OEIS b-file terms.
- `verify.py` — independent verification script; log in `logs/verify.log`.
- `manifest.sha256` — SHA-256 manifest for all files except itself.

## Frontier and sources checked (all fetched 2026-12-25)

- `https://oeis.org/A401834` and `https://oeis.org/A401834/b401834.txt`:
  definition matches (every integer `m` has at most two representations
  `m=x*y`, `x<y`, `x,y∈S`, comment `g_3(n)` in Erdős Problem 796); 65 terms
  ending `a(65)=50`; author Seiichi Manyama (Nov 07 2026); page last modified
  Dec 25 15:39 EST 2026.
- `https://www.erdosproblems.com/796`: definition of `g_k(n)`, question about
  second-order asymptotic of `g_3(n)`; page last edited 21 Dec 2026; recent
  developments says "This project claims a proof." (asymptotic claim, not a
  finite exact table).
- `https://erdosproblemaday.com/problem/796`: marked OPEN LEAN, database
  updated 2026-11-29; references A401834; no finite exact extension beyond
  the 65-term b-file was found.
- `https://mathmining.xyz` (HTML parsed `const RAW`, `const NOORIG`):
  1712 RAW rows, 531 distinct problems, **zero rows for #796**; no NOORIG
  entry for #796; 91 RAW rows by `thealex9817`, none on #796.  No prior ruby
  for #796.

## Limitations

- Exact values are established only for `n=66..75` (plus n=65 confirmation).
- Optimality is solver-trusted, not independently proof-certified; only
  witness validity and small-n brute force are independently verified.
- `n=76..500` are explicit lower bounds only; no matching upper bounds.
- No asymptotic or proof-of-claim work is attempted; the asymptotic problem
  #796 is unrelated to this finite computation.
