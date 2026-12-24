# Erdős problem #393 (OEIS A388302): exact values of f(n) for n = 2..500

## Claim

We compute the **exact, provably minimal** span `f(n)` for every `n = 2..500`, extending
the previously documented OEIS table (78 terms, `n = 2..79`) by **421 new exact terms**
(`n = 80..500`), each with an explicit factorization certificate. Unlike the heuristic
searches behind the existing OEIS extensions, our search is **exhaustive**: for every
`n <= 500` we prove that no factorization of `n!` into distinct integers of span
`< f(n)` exists.

## Definition and offset

From [Erdős problem #393](https://www.erdosproblems.com/393) and
[OEIS A388302](https://oeis.org/A388302) (offset 2, 3):

> `f(n)` is the smallest `m >= 1` such that `n! = a_1 * ... * a_t` with
> `a_1 < ... < a_t` and `m = a_t - a_1` (distinct positive integers, `t >= 2`).

Because `m >= 1`, `t >= 2`; every `a_i` divides `n!`. For `n = 2`, `2! = 1*2` gives
`f(2) = 1`. For `n >= 3`, `n! = 2*3*...*n` gives the trivial upper bound
`f(n) <= n - 2`.

## Method (exhaustive exact search)

Let `E_p = v_p(n!)` for primes `p <= n`, and for `t >= 2` let
`G_t = (n!)^(1/t)`, `b_t = floor(G_t)` (computed exactly with GMP `mpz_root`).

**Completeness lemma.** Suppose `n! = a_1 * ... * a_t` is a factorization into
distinct positive integers with span `m <= n - 2` and `t >= 2`. Then:

1. `t <= m + 1 <= n - 1` (distinct integers in a window of length `m + 1`).
2. `a_1^t <= n! <= (a_1 + m)^t`, so `a_1 <= G_t <= a_1 + m <= a_1 + (n - 2)`.
3. `n!` is never a perfect power for `n >= 2` (Erdős–Selfridge theorem on products
   of consecutive integers), hence `G_t` is irrational and `a_1 < G_t`, so
   `a_1 <= b_t`. Combined with (2), `a_1` is a divisor of `n!` lying in
   `[b_t - (n - 3), b_t]` (we use the slightly wider `[b_t - (n - 2), b_t]`).
4. Every factor `a_i` is a divisor of `n!` lying in
   `[a_1, a_1 + (n - 2)] ⊆ [b_t - (n - 2), b_t + (n - 2)]`.

Therefore enumerating, for every `t = 2..n-1`, all divisors `x = a_1` of `n!` in
`[b_t - (n - 2), b_t]` and all divisors of `n!` in `[x, x + current_best]`, then
solving the subset-product problem exactly for every span `m = 1..current_best`,
is a **complete** search: the smallest `m` attained is exactly `f(n)`.

**Subset-product solver.** For a window `W` (divisors of `n!` in `[x, x+m]`, with
`x` and `x+m` forced into the selected set `S`), let `T_p = sum_{d in W} v_p(d)`.
A solution `S` with product `n!` exists iff the *unused* elements
`U = W \ S` satisfy `sum_{d in U} v_p(d) = T_p - E_p` for every prime `p <= n`.
This is decided by an exhaustive depth-first search over the inner window elements
with exact integer suffix-sum pruning; no floating-point quantity decides
admissibility (doubles are used only for a conservative `1e-6` log upper-bound
prune, far above double rounding error). Every candidate solution is re-checked
by an exact GMP product equality `prod(S) == n!`.

Implementation: `code/search_exact.cpp` (C++17 + GMP), single-threaded,
`nice -n 10`, peak RSS well under 100 MB.

## Results

- Exact values `f(n)` for **all `n = 2..500`** (499 terms), continuous with no gaps.
- **78 known OEIS terms (`n = 2..79`) reproduced exactly** (`a(79) = 72`).
- **421 new exact terms (`n = 80..500`)**; first new values:

| n | 80 | 81 | 82 | 83 | 84 | 85 | 86 | 87 | 88 | 89 | 90 | 91 | 92 | 93 | 94 | 95 | 96 | 97 | 98 | 99 | 100 |
|---|----|----|----|----|----|----|----|----|----|----|----|----|----|----|----|----|----|----|----|----|-----|
| f(n) | 76 | 78 | 78 | 78 | 81 | 81 | 82 | 82 | 82 | 82 | 86 | 86 | 87 | 88 | 89 | 89 | 92 | 92 | 93 | 94 | 96 |

- Maximum span in the range: `f(500) = 495` (`f(n) <= n - 2`, and `f(500) = 495`
  is the maximum). Record highs occur at 267 values of `n` in `2..500`; the last
  is `f(500) = 495`.
- Total search time (sum over `n = 2..500`): ~973 s (~16 min) on one core;
  per-`n` time at `n = 500` is a few seconds.
- Sample certificate (`n = 80`, `f(80) = 76`, 56 factors, span `172 - 96 = 76`):
  `96,98,99,100,102,104,105,106,108,110,111,112,114,115,116,117,118,120,121,122,124,125,126,128,130,132,133,134,135,136,138,140,141,142,144,145,146,147,148,150,152,153,154,155,156,158,160,161,162,164,165,168,169,170,171,172`.

Files:
- `results/a388302_bfile.txt` — b-file style `n f(n)` for `n = 2..500`.
- `results/certificates_80_500.txt` — explicit factorization for every new term.
- `results/summary.json` — full sequence, record highs, statistics.
- `logs/exact_*.txt` — raw per-`n` output (stats and certificate) from the exhaustive search.

## Reproduction commands

```sh
cd /home/alexis/Documentos/git/General/erdos/393/code
export TMPDIR=$PWD/.tmp   # avoids /tmp quota on this host
g++ -O3 -march=native -I/home/linuxbrew/.linuxbrew/include search_exact.cpp \
    -L/home/linuxbrew/.linuxbrew/lib -lgmp -Wl,-rpath,/home/linuxbrew/.linuxbrew/lib \
    -o search_exact
OMP_NUM_THREADS=2 nice -n 10 ./search_exact 2 79  ../logs/exact_2_79.txt 10
OMP_NUM_THREADS=2 nice -n 10 ./search_exact 80 120 ../logs/exact_80_120.txt 10
# ... (see logs/ for the exact chunk boundaries covering 2..500)
cd ..
python3 verify.py
python3 code/make_results.py
```

## Independent verification

`verify.py` uses only Python arbitrary-precision integers and does **not** reuse the
C++ search code. It checks:

1. All 499 certificates: factors distinct, sorted, positive, `max - min = f(n)`,
   `prod(factors) == math.factorial(n)` exactly.
2. All 78 OEIS b-file terms (`n = 2..79`) reproduced.
3. Continuity of `n = 2..500` and `f(n) <= n - 2`.
4. `--recheck N`: an independent from-scratch exhaustive re-implementation of the
   completeness lemma (Python integer `n`-th roots, divisor enumeration, DFS subset
   search) confirming that no factorization of span `< f(N)` exists.
   Executed successfully for `N = 80, 100, 120, 150, 200`; all agree exactly
   (`f(80)=76`, `f(100)=96`, `f(120)=114`, `f(150)=146`, `f(200)=193`).

Observed verification output:

```
OK: 499 certificates verified exactly (distinctness, span, product = n!)
OK: all 78 known OEIS A388302 terms (n=2..79) reproduced exactly
OK: continuous range n=2..500 (499 terms); new terms beyond 79: 421
```

## Context and novelty

- Erdős and Graham ([ErGr80, p. 76](https://www.erdosproblems.com/393)) posed the
  behavior of `f(n)`; Berend–Osgood (1992) and Bui–Pratt–Zaharescu (2023) give
  bounds for `F_m(N) = #{n <= N : f(n) = m}`, and Luca (2002) proved
  `f(n) -> infinity` conditionally on ABC (recently claimed unconditional via a
  claimed ABC resolution). The problem remains open.
- OEIS [A388302](https://oeis.org/A388302) (status approved, last modified
  2026-12-24) lists only **78 terms, `n = 2..79`**: `a(23)-a(40)` by Andrew
  Howroyd, `a(41)-a(79)` by David A. Corneth. Its b-file ends at `n = 79`,
  `a(79) = 72`. The OEIS programs (Corneth's PARI `a388302.gp.txt`, Howroyd's
  PARI, Charlie Liou's Python geometric-mean heuristic) search windows around
  `(n!)^(1/k)` with the heuristic restriction `[b-2, b+n]` (or sampling);
  they do **not** prove exhaustiveness over all possible minimal factors
  `a_1 ∈ [b_t - (n-2), b_t]`. Liou's public script covers only `n = 21..49`.
- **What is new here:** 421 exact values for `n = 80..500`, far beyond the
  published/documented range, together with (a) a complete enumeration of all
  candidate windows implied by the geometric-mean bound over `t = 2..n-1`,
  giving **proven minimality** rather than heuristic minimality, and (b) explicit
  factorization certificates for every new term. No previously documented source
  lists values of A388302 beyond `n = 79`.

## Limitations

- Results cover `n <= 500`; extending further is possible but the exhaustive
  divisor enumeration and DFS grow with `n` (n=500 takes a few seconds; cost
  grows superlinearly).
- The completeness argument relies only on elementary inequalities and the
  Erdős–Selfridge theorem (n! not a perfect power); it is independent of any
  unproven conjecture. It does **not** resolve the asymptotic behavior of `f(n)`
  asked by Erdős; it only provides exact data and proofs for the finite range.
- `verify.py --recheck N` is exponential in the window size and was run only for
  `N ∈ {80, 100, 120, 150, 200}`; for all other `n`, the C++ exhaustive search
  plus exact certificate verification (and the shared completeness lemma) is the
  evidence.
