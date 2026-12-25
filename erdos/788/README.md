# Erdős problem #788 / OEIS A401830 — finite computational package

This directory is a self-contained computational package for **Erdős Problem
#788** and its OEIS sequence **A401830**, built on 2026-12-25.  It verifies the
exact definition/offset/frontier from live sources, reproduces a prefix with
two independent programs, and records an honest partial result: **no new exact
term beyond the published 40-term frontier was certified**, and the proposed
range n=500–1000 is explicitly out of reach within the 45-minute budget.

## Exact definition, offset, frontier

From <https://www.erdosproblems.com/788> and <https://oeis.org/A401830>:

> a(n) = min_{B ⊆ {2n+1, …, 4n−1}} ( |B| + max{ |C| :
> C ⊆ {n+1, …, 2n−1}, c₁+c₂ ∉ B for all distinct c₁,c₂ ∈ C} ).

This is the integer `f(n)` of Erdős Problem 788, with **offset 1** and
`a(1)=0`.  OEIS gives 40 terms only (`n=1..40`):

```
0,1,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13,13,14,14,
15,15,15,16,16,16,17,17,17,18,18,18
```

and the monotonicity formula `a(n-1) <= a(n) <= a(n-1)+1` for `n>=2`.
The published b-file endpoint <https://oeis.org/A401830/b401830.txt> is
synthesized from the entry and also stops at `n=40`.

Equivalent finite formulation used in the code: set `N=n-1`, vertices
`{1,…,N}`, shifts `T ⊆ {3,…,2N-1}`, graph `G_T` with edge `i--j` (`i≠j`)
iff `i+j ∈ T`.  Then `a(n) = g(N) = min_T (|T| + α(G_T))`, with
`B={2n+t : t∈T}` and `C={n+i : i∈C_indices}`.

## What is in this package

* `code/exact_search.cpp` — exact exhaustive search for `g(N)` (N=0..16 run;
  all T subsets by symmetry, exact Tomita maximum independent set).
* `code/beta_table.cpp` — exhaustive auxiliary table
  `β(N,k)=min_{|T|=k} α(G_T)` for N=4..26, k=1..5 with witnesses.
* `code/sa_witness.cpp` — stochastic local-search witness finder for explicit
  upper bounds (clearly not an optimality proof; alpha is then computed exactly).
* `code/verify_independently.py` — independent Python verifier (standard
  library only): direct original-definition brute force for n=1..8,
  independent maximum-independent-set check of every witness, published-prefix
  checks, MathMining/live-source extract checks.
* `results/oeis_A401830_b_file.txt` — saved live b-file (40 lines).
* `results/oeis_A401830_metadata.txt` — saved live OEIS metadata.
* `results/live_sources_checks.txt` — dated extracts from the four live URLs.
* `results/mathmining_check.txt` — parsed live MathMining RAW/NOORIG check.
* `results/exact_n1_17.txt` — exact exhaustive values and witnesses n=1..17.
* `results/beta_table_k1_5_N4_26.tsv` — exhaustive β table + witnesses.
* `results/sa_upper_bound_raw.txt` — explicit upper-bound witnesses.
* `results/summary.txt` — compact frontier/checks/limitations summary.
* `logs/` — compile/run logs, timing/RSS, independent verification log,
  live-source fetch log, and consolidated `commands.txt`.
* `manifest.sha256` — sorted SHA-256 manifest of every non-manifest file.

## Results and honest limitations

1. **Exact verified prefix.** Direct original-definition brute force confirms
   n=1..8. Exhaustive C++ search confirms n=1..17 (N=0..16) and matches the
   OEIS prefix; all supplied witnesses are independently rechecked by Python.
2. **Auxiliary exact table.** β(N,k) was exhaustively computed for N=4..26,
   k=1..5 (115 entries); its minimum `k+β` matches published A401830 for
   n=5..27. (N=27 was cut off by the per-run timeout and discarded.)
3. **No new exact term beyond n=40.** Deciding `a(41)` requires excluding all
   B with `|B|+α(G_B) ≤ 18` (and exact optimization at N≈40 is already a
   large search over `k`-subsets of ~77 sums). We certify only an upper bound:
   `B` from `T={22,34,38,42,44,56}` at N=40 has `k=6, α=13`, giving
   `a(41) ≤ 19`; with OEIS monotonicity `a(41) ≥ a(40)=18`, so
   **18 ≤ a(41) ≤ 19**. We did not extend exactly to n=500–1000.
4. **Heuristic vs exact.** The stochastic search only provides upper-bound
   witnesses; their α-values are exact and independently rechecked, but no
   heuristic failure is treated as a lower bound. All lower-bound claims are
   limited to the exhaustive ranges listed above.
5. **Live-source checks.** MathMining RAW (1712 rows) contains problem 788 as
   `zsq9qp|788|2026-12-15|Colby J|SOLVED|EXPOSITION`; 788 is not in NOORIG and
   no row for 788 signed `thealex9817` exists (no our ruby).

## Resource compliance

All computation was single-threaded (`taskset -c 0`, no OpenMP), run with
`nice -n 10`, peak RSS observed ≤ 13 MB (limit 512 MB), no file > 100 MB
(largest is the 474 KB MathMining source snapshot in scratch, not copied here),
scratch in `/tmp/opencode/788`, and no git add/commit/push.

## Reproduce

```sh
cd /home/alexis/Documentos/git/General/erdos/788
# compile
g++ -O3 -march=native -std=c++17 code/exact_search.cpp -o code/exact_search
g++ -O3 -march=native -std=c++17 code/beta_table.cpp  -o code/beta_table
g++ -O3 -march=native -std=c++17 code/sa_witness.cpp  -o code/sa_witness
# exact prefix (N=0..16, ~3 s)
nice -n 10 taskset -c 0 code/exact_search 0 16
# auxiliary exact table (N=4..26,k=1..5)
nice -n 10 taskset -c 0 code/beta_table 4 26 1 5
# independent verification (all checks must pass)
python3 code/verify_independently.py
# recover exact saved outputs
sha256sum -c manifest.sha256
```

See `body.txt` for the compact submission body ending in `claim=partial`.
