# Erdős #1206 — exact a(N) for N = 440..443 and verified lower bounds to N = 500

## The claim

Let `a(N)` be the largest size of `A ⊆ {1,...,N}` such that the set of
cubes `{a^3 : a ∈ A}` is a Sidon set (all unordered sums `a^3+b^3`,
`a ≤ b` in `A`, are distinct).  Equivalently, if `D = {1,...,N} \\ A`,
then `A` is cube-Sidon iff `D` meets every taxicab quadruple
`{a,b,c,d}` with `a^3+b^3 = c^3+d^3` and all four terms distinct in
`{1,...,N}`.  Thus `a(N) = N - τ(N)`, where `τ(N)` is the minimum
hitting-set size of these quadruples.

New exact values (extending the verified frontier `N ≤ 439` of
backlands420, whose `a(439)=351`, `τ(439)=88`):

| N | a(N) | τ(N) |
|---|---|---|
| 440 | 351 | 89 |
| 441 | 352 | 89 |
| 442 | 353 | 89 |
| 443 | 354 | 89 |

Also provided: explicit verified cube-Sidon subsets `A ⊆ {1,...,N}` for
every `N = 444..500`, giving lower bounds `a(N) ≥ |A|` (from 354 at
N=444 to 383 at N=500).  These are explicitly labelled lower bounds, not
exact values.

**Upper-bound proof status (stated plainly).** For `N=440`, `τ(440) ≥ 89`
is **solver-trusted**: HiGHS 1.16.1 solved the hitting-set MIP to
`Optimal` with objective `89` and dual bound `89` (15,642 nodes,
137.41 s; `logs/highs_N440.log`).  It is not accompanied by an
independently checkable integer proof tree.  For `N=441,442,443`,
`τ(N) ≤ 89` follows from the explicit 89-element hitting set in
`results/witness_D_440_443.json`, and `τ(N) ≥ τ(440) ≥ 89` by
monotonicity (conditional on the same solver-trusted bound at N=440).

## Method

- Enumerate all collision quadruples from exact integer cube sums up to
  N=500 (455 quadruples up to 439; 458 at 440; 463 at 443; 566 at 500).
  All collisions have four distinct terms; no
  diagonal `a=b` collision occurs (`x^3+y^3=2z^3` has no positive
  solution with `x≠y`).
- Baseline `N ≤ 439`: reuse backlands420's `table.json` (commit
  `ad3e22d` of `github.com/backlands420/erdos-1206-exact-to-439`); we
  ran its `check.py` on the full chain and it verified all 89 upper
  witness sets and all 88 lower-bound certificates (207,830 tree nodes).
- Exact `N = 440..443`: HiGHS MIP (one binary variable per vertex,
  one `sum ≥ 1` row per collision quadruple, minimize `sum x_v`) gave
  optimal `τ(440)=89`; the optimal solution at N=443 (a size-89 hitting
  set `D`) hits every quadruple up to 443.  Complements
  `A_N = {1,...,N} \\ D` give explicit Sidon witnesses of sizes
  351, 352, 353, 354 for N=440,441,442,443 respectively.
- Lower bounds `N = 444..500`: starting from the size-89 witness `D`,
  greedily add vertices to hit newly appearing collision quadruples,
  prune redundant vertices, and take `A_N = {1,...,N} \\ D`.  Every
  resulting `A_N` is checked to have all unordered cube sums distinct.

## Results

Exact rows `N=440..443` are in `results/exact_values.json`; explicit
witness sets `A_N` are in `results/exact_witnesses.json`; the shared
89-element hitting set is in `results/witness_D_440_443.json`.
Counts/endpoints:

- `a(439)=351 → a(440)=351` (τ jumps 88→89), then
  `a(441)=352, a(442)=353, a(443)=354`.
- Lower-bound witnesses for `N=444..500` are in
  `results/lower_bounds_444_500.json`: sizes 354 (N=444), 355 (N=445),
  357 (N=450), 362 (N=460), 368 (N=470), 373 (N=480), 377 (N=490),
  383 (N=500).  All are lower bounds only.

## Verification

`python3 verify.py` (exact integer arithmetic, standard library only):

1. Rebuilds all collision quadruples up to 500 and asserts no diagonal
   collision and every edge has 4 distinct vertices.
2. Checks the baseline N≤439 table: τ monotone with steps 0/1, anchors
   `a(191)=159`, `a(300)=244`, `a(439)=351`, all 89 baseline upper
   hitting sets cover every quadruple, and the upstream checker log
   records "all lower bounds verified" (207,830 nodes).
3. For each exact `N=440..443`: checks the explicit `A_N` is a sorted
   subset of `{1..N}` of the stated size, all unordered cube sums
   `a^3+b^3` (`a≤b` in `A_N`) are distinct, and its complement hits
   every collision quadruple ≤N; checks monotonicity.
4. Checks the shared size-89 hitting set hits every quadruple ≤443.
5. For every `N=444..500`: checks the explicit lower-bound witness is a
   cube-Sidon subset of the stated size.
6. Negative controls: `{1,9,10,12}` (taxicab `1^3+12^3=9^3+10^3`) is
   rejected; adding the fourth vertex of a collision edge to an exact
   witness is rejected; dropping or duplicating an element is rejected.

Logs: `logs/baseline_backlands_check.log`, `logs/highs_N440.log`,
`logs/gen_lower.log`, `logs/frontier_check.log`, `logs/verify.log`,
`logs/attempt_N444_prefix.log`, `logs/commands.log`.  `verify.py` runs
in ~2.2 s.

## Limitations

- Only four new exact values (`N=440..443`) are claimed.  For
  `N=444..500` only explicit lower bounds are delivered, not exact
  values.  Blocker: deciding whether a size-89 hitting set exists at
  N=444 (or proving `τ(444) ≥ 90`) is computationally hard for the
  solvers tried: HiGHS at N=444 found a feasible size-90 hitting set
  but hit a 120 s time limit with dual bound only 87, and a 240 s run
  with prefix rows also hit its limit (feasible 91, dual bound 89;
  `logs/attempt_N444_prefix.log`); CP-SAT did not settle the cap-89
  feasibility within its limits; upstream-style integer certificate
  generation for N=440 did not finish in the time budget either.
- The upper bound at N=440 is solver-trusted (HiGHS optimal status and
  dual bound), not an independently checkable certificate tree;
  `N=441..443` inherit this assumption via monotonicity.
- Only membership/value questions for `a(N)` are addressed; no claim
  about the asymptotic question `a(N) ≫ N`, no Lean proof, no human
  referee.

## Novelty / frontier (dated 2026-12-25)

- Problem page `https://erdosproblemaday.com/problem/1206` (OPEN,
  updated 2026-04-04).  Attempts listed: `5ahwph` backlands420
  VERIFIED 2026-12-25 (`a(N)` proved exact for all `N≤439`, 39 new
  values for N=401..439, `a(401)=323`, `a(425)=341`, `a(439)=351`);
  `tzjs2f` Bitmatico VERIFIED 2026-12-23 (upper bound 0.9N for N≥34,
  limsup≤0.898373); `gb3dk7` jartox11 PARTIAL 2026-12-21 (exact
  N=375..400); two Txena submissions (large-set lower bounds and Lean
  bounds, not exact table).
- Working report: exact table only through N=191 (`g3(191)=159`).
- OEIS A401479 / b-file: 300 terms, `n=1..300`, ending `a(300)=244`
  (`https://oeis.org/A401479`, read 2026-12-25).  Hua Tu et al. certify
  to N=374; jartox11 375..400; backlands420 401..439.
- MathMining raw (`https://mathmining.xyz`, fetched 2026-12-25) lists
  the same five #1206 submission rows (two VERIFIED, three PARTIAL)
  and **zero** `thealex9817` rows on #1206.
- Backlands repo accessible (HTTP 200); tarball commit `ad3e22d`
  downloaded; `SHA256SUMS` checked; `check.py` rerun and passed.
- Novelty: first exact values beyond the verified frontier N=439
  (N=440..443) and explicit verified Sidon lower bounds through N=500.
  Dated search statement, not a priority claim.
