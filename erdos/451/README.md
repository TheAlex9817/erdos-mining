# Erdős problem 451 (OEIS A386620) — exact computation beyond k = 209

## Claim

For k = 210, **a(210) > 10^21**, proved by an exhaustive exact CRT
residue-class branch-and-bound over the interval
(a(209), 10^21] = (19651152506874274343, 1000000000000000000000].
No exact value of a(210) is claimed. See `body.txt` and
`results/new_terms.json`.

## Exact definition

For an integer k >= 1, let n_k (OEIS A386620 a(k)) be the smallest integer
N > 2k such that the product prod_{i=1..k} (N - i) has no prime factor p with
k < p < 2k.

Equivalence used throughout: for a prime p in (k, 2k), p divides one of the
k factors N-1, ..., N-k if and only if N mod p lies in {1, ..., k}, because
1 <= i <= k < p and i = N mod p in that case; N mod p = 0 means p | N, which
is not one of the factors. Hence the condition is exactly

    N mod p in {0} union {k+1, ..., p-1}   for every prime p with k < p < 2k,

equivalently N mod p NOT IN {1, ..., k} for every such prime.

## Method

Exact CRT branch-and-bound (independent C++ implementation, `code/solver.cpp`):

* State `(lower, mod, mask)`: every descendant is `N = lower + mod * t`
  (t >= 0), and all primes indexed by `mask` are already satisfied (they
  divide `mod`, so adding `mod * t` never changes their residues).
* At each node, choose the smallest unprocessed prime p violated by `lower`
  (i.e. `lower mod p` in [1, k]). Any valid descendant must use a multiplier
  t in [0, p-1] with `(lower + mod*t) mod p` in {0} union {k+1, ..., p-1}.
* The forbidden multiplier set is the arithmetic progression
  `{(1 - a)*g + j*g mod p : j = 0..k-1}`, where `a = lower mod p` and
  `g = (mod mod p)^{-1} mod p`. Its bitmask is a cyclic rotation of a
  precomputed base pattern, so branching takes O(1) machine words per node
  (no big-integer divisions in the hot loop). Children are enumerated in
  increasing t order; the interval upper bound prunes all children >= best.
* All arithmetic uses 128-bit integers (exact while candidates stay below
  2^128 ~ 3.4e38; the solver refuses upper bounds above 1e35). Modular
  reduction of a 128-bit value by p < 512 uses Barrett reduction with
  precomputed magic constants (three 64-bit steps). Observed throughput:
  ~14 million nodes/second/core.
* Two disjoint numeric intervals are searched in parallel by
  `code/parallel_search.py` (2 processes, `nice -n 10`).

Monotonicity: if k is composite, the prime window (k, 2k) contains the window
(k-1, 2k-2), so every N valid for k is also valid for k-1, giving
n_k >= n_{k-1}. For k = 210 this gives n_210 >= a(209), and the inequality is
strict because `19651152506874274343 mod 419 = 121` lies in [1, 210]. The
search therefore starts at floor = a(209).

## Results

| k | Result | Nodes | Wall time |
|---|--------|-------|-----------|
| 210 | a(210) > 10^21 (exhaustive over (a(209), 10^21]) | 87,744,715,623 | 1136.9 s (2 cores) |

Interval breakdown (see `logs/n210_to_1e21.log` and `logs/range_210_*.out`):

* (19651152506874274343, 509825576253437137171]: 43,871,234,810 nodes, NONE
* (509825576253437137171, 1000000000000000000000]: 43,873,480,813 nodes, NONE

Calibration against published terms: all a(1)..a(161) from the OEIS b-file
were reproduced exactly (assertion on each term); a(162) =
5029249949541309996 was reproduced with 771,169,386 nodes in 55.6 s.
`verify.py` rechecks all 209 published terms by the residue and direct-product
criteria.

## Reproduction

    cd /home/alexis/Documentos/git/General/erdos/451
    g++ -O3 -std=c++20 -march=native -o code/solver code/solver.cpp
    python3 verify.py
    bash reproduce.sh

`reproduce.sh` rebuilds both C++ tools, runs the 30-term calibration, and
re-executes the exact k = 210 search to 10^21 on 2 cores (~19 minutes).

## Verification

`verify.py` checks each term by two independent exact criteria:
(1) residue criterion: `N mod p not in [1, k]` for all primes p in (k, 2k);
(2) direct product criterion: `gcd(N - i, P) == 1` for i = 1..k where
`P = prod_{k < p < 2k} p` (no factorization of large N - i required).
The lower bound a(210) > 10^21 is a proof by exhaustive enumeration of all
admissible CRT classes in the interval; every leaf of the search tree either
violates a prime-window constraint or reaches the interval bound.

## Novelty / Context

* Erdős problem 451 (https://www.erdosproblems.com/451) asks for an estimate of
  n_k; Erdős conjectured n_k < e^{o(k)} and n_k > k^d for every constant d.
  van Doorn and Tang (arXiv:2606.19863, 2026) proved
  n_k > exp(c (log k)^2 / log log k). Adenwalla's trivial upper bound is
  n_k <= prod_{k < p < 2k} p = e^{O(k)}.
* OEIS A386620 (https://oeis.org/A386620) publishes 209 exact terms
  (b-file `results/b386620.txt`, last term a(209) = 19651152506874274343),
  with an exact residue-class C++ search by William Alexander Carney linked
  from the entry. No published term or bound for k = 210 appears there.
* Our contribution: an independently implemented exact CRT search, calibrated
  on 162 published terms, certifying the new bound a(210) > 10^21 (a factor
  ~50.9 beyond the previous known lower bound a(209)). This is a new
  verified partial result for k beyond the published 209 terms.

## Limitations

The exact value of a(210) is not determined. From the naive density
prod_{210<p<420}(1 - 210/p) = 1.375e-22, the first admissible N is expected
near 7e21, so computing a(210) exactly requires extending the exhaustive CRT
search by roughly another factor of 7-10 in N (several hours on 2 cores with
this implementation). No claim about a(k) for k > 210 is made.

An attempted extension to 1.4e21 (`logs/n210_1e21_to_1p4e21.log`) hit its
540 s time budget before either interval completed; its empty worker logs are
retained for transparency, and no bound beyond 10^21 is claimed from it.
