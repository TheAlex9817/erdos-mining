# Erdős problem #1003 / OEIS A001274 — restricted ω(O)=4, 5 ∤ O list extended to O ≤ 10^85

## Problem

Erdős problem #1003 asks whether there are infinitely many positive integers
n with φ(n) = φ(n+1) ([Er85e], [EPS87], [erdosproblems.com/1003]).  OEIS
A001274 lists the solutions n; its b-file is complete through 10^15 (42,499
terms).

For a solution write O for the odd member and E for the even member of
{n, n+1}.  Let T = rad(O) (product of the distinct odd primes dividing O) and
ω(O) the number of distinct primes dividing O.

## The claim (partial, exact finite extension)

This package gives a **partial computational extension of the restricted
solutions with ω(O) = 4 and 5 ∤ O**:

> For every solution of φ(n) = φ(n+1) with ω(O) = 4 and 5 ∤ O and O ≤ 10^85,
> the only solutions are
> n ∈ {5186, 5187, 525986, 7378371} (O ∈ {5187, 525987, 7378371}).
> In particular there is **no solution with ω(O)=4, 5 ∤ O in
> (7,378,371, 10^85]**.

This extends the published restricted-list frontier from O ≤ 10^80 to
O ≤ 10^85 (five more orders of magnitude in the bound, 22,409,021 candidate
exponent vectors versus 17,487,294 at 10^80).  A fresh independent exhaustive
recomputation also re-verifies the published 10^80 list from scratch, and a
second independent base-3 implementation exhaustively checks the **new band**
(10^80, 10^85] (4,921,727 candidate vectors) and finds zero hits.

## Documented frontier (fetched live 2026-12-25)

- `https://mathmining.xyz/` (`const RAW`, 1,712 rows): problem 1003 has exactly
  one row, `gudrtb|1003|2026-12-24|Nicolas Fernando Martini|PARTIAL|PARTIAL`.
  `gudrtb` is **not** in `const NOORIG` (160 entries).  `thealex9817` has 91
  rows and **no** row for 1003.
- `https://www.erdosproblems.com/1003`: open question; upper bound
  x/exp((log x)^{1/3}) from [EPS87]; OEIS A001274; formalised.
- `https://erdosproblemaday.com/problem/1003` and
  `https://erdosproblemaday.com/report/1003`: working report (2026-07-28)
  proves the radical-kernel bijection, classifies ω(O) ≤ 3 radicals
  {105,165,195,255} and computes all ω(O) ≤ 3 solutions through
  O ≤ 2^64−1 (15 solutions).
- `https://erdosproblemaday.com/submission/gudrtb` (Nicolas Fernando
  Martini, PARTIAL, 2026-12-24; repo
  `https://github.com/rolottr/erdos-1003-totient-radical-frontier`):
  - Theorem 1: O > 1 and 3 ∤ O ⇒ ω(O) ≥ 7.
  - Theorem 2: 5 ∤ O and ω(O) ≤ 4 ⇒ rad(O) ∈
    {3003,3927,4389,4641,5187,5313} (besides n=1,3,15).
  - Smooth-exponent Fermat criterion avoiding factorization.
  - Claimed exhaustive searches: ω(O) ≤ 3 through 10^200 (15 solutions) and
    ω(O)=4, 5 ∤ O through 10^80 (4 solutions).  The EPAD review (2026-12-25)
    accepted the structural arguments but did **not** rerun the searches
    beyond 10^20.
- OEIS A001274: 42,499 terms < 10^15 (largest 999,628,162,357,724);
  (5186,5187) is the only consecutive pair.

## Structural reductions used (independently re-proved by the verifier)

1. **Radical-kernel bijection.**  With R = rad(n), S = rad(n+1),
   g = gcd(φ(R),φ(S)), u = φ(R)/g, v = φ(S)/g, φ(n)=φ(n+1) iff
   n = Rv, n+1 = Su, Su − Rv = 1, and every prime of v divides R while every
   prime of u divides S.  This yields an explicit certificate for each
   solution and is checked for all four solutions in `results/solutions.tsv`.
2. **Necessary inequality.**  Since E is even, φ(E)/E ≤ 1/2 and hence
   2φ(T) ≤ T+1.
3. **Radical classification** (from (2)):
   - ω(O) ≤ 3: rad(O) ∈ {1,3,15,105,165,195,255} (with O=1,3,15 for the
     first three; ω=3 radicals 105,165,195,255).
   - ω(O) = 4, 5 ∤ O: rad(O) ∈ {3003,3927,4389,4641,5187,5313}.
   - The 5 | O, ω(O)=4 branch has infinitely many admissible radicals:
     T = 3·5·7·q satisfies 2φ(T) ≤ T+1 for every prime q > 7, hence the
     5 ∤ O restriction in the frontier.
4. **Smooth-exponent Fermat criterion.**  Let E ∈ {O−1, O+1},
   φ_ps = primes(φ(T)) ∪ primes(T), and strip from E all prime factors in
   strip_ps = φ_ps \ primes(T), leaving M.  If φ(E)=φ(O), then M is
   squarefree, every prime ℓ | M satisfies (ℓ−1) | φ(O), and for every g
   coprime to M (in particular g=2 and g=3, since 2 ∈ strip_ps and every
   radical prime divides O but not E)
   g^{φ(O)} ≡ 1 (mod M).
   Candidates passing this necessary test are called *hits*; actual
   solutions are a subset of the hits.

The two implementations additionally prefilter candidates by small forbidden
primes q ∉ φ_ps for which (q−1) can never divide φ(O) for any candidate
exponent vector (either q−1 has a prime factor outside φ_ps, or a prime factor
outside O's radical exceeds its fixed exponent in φ(T)).  This prefilter is
necessary-only and sound; the verifier independently re-derives the radical
classification and checks every hit exactly.

## Method and implementations

- **Primary solver — `code/search1003.cpp`** (base 2, single thread, GMP).
  Enumerates every O = ∏ p_i^{a_i} (a_i ≥ 1) ≤ 10^85 for all six radicals
  (22,409,021 candidates), strips strip_ps from E=O±1, and checks
  2^{φ(O)} ≡ 1 (mod M).  Forbidden-prime prefilter: first 128 admissible
  forbidden primes q ≤ 4000 (static smoothness/cap test).  Records all hits
  with their exponent vectors.
- **Independent second solver — `independent_verification/search_band.cpp`**
  (base 3, single thread, GMP).  Independently written: primes recursed in
  reverse order, larger forbidden-prime set (q ≤ 6000, first 200), tests only
  the new band O ∈ (10^80, 10^85] (4,921,727 tested candidates, zero hits).
- **Independent verifier — `independent_verification/verify.py`** (stdlib
  Python).  Re-proves the radical classification with exact integer
  arithmetic; independently counts all lattice points at 10^80 and 10^85 (also
  matching the reference `out_a.json`/`out_b.json` counts at 10^80); checks
  every hit from both solvers by exact factorization, exact totient equality,
  and radical-kernel certificate; and cross-checks the OEIS b-file prefix.

## Results

Full per-radical data: `results/radicals.tsv`; full hit list:
`results/hits.tsv`; witnesses and certificates: `results/solutions.tsv`;
machine summary: `results/summary.json`.

| rad(O) | prime factors | φ(T) | strip primes | cands ≤10^80 | cands ≤10^85 | primary hits | indep. band cands | indep. band hits |
|---:|---|---:|---|---:|---:|---:|---:|---:|
| 3003 | 3·7·11·13 | 1440 | 2,5 | 3,340,763 | 4,280,000 | 7 | 939,237 | 0 |
| 3927 | 3·7·11·17 | 1920 | 2,5 | 3,015,397 | 3,863,831 | 3 | 848,434 | 0 |
| 4389 | 3·7·11·19 | 2160 | 2,5 | 2,897,863 | 3,713,529 | 5 | 815,666 | 0 |
| 5313 | 3·7·11·23 | 2640 | 2,5 | 2,715,467 | 3,480,248 | 3 | 764,781 | 0 |
| 4641 | 3·7·13·17 | 2304 | 2 | 2,813,723 | 3,605,849 | 0 | 792,126 | 0 |
| 5187 | 3·7·13·19 | 2592 | 2 | 2,704,081 | 3,465,564 | 4 | 761,483 | 0 |
| **total** | | | | **17,487,294** | **22,409,021** | **22** | **4,921,727** | **0** |

Exact solutions (ω(O)=4, 5 ∤ O, O ≤ 10^85):

| n | O | E | rad(O) | O factorization | E factorization | φ(n)=φ(n+1) |
|---:|---:|---:|---:|---|---|---:|
| 5,186 | 5,187 | 5,186 | 5187 | 3·7·13·19 | 2·2593 | 2,592 |
| 5,187 | 5,187 | 5,188 | 5187 | 3·7·13·19 | 2²·1297 | 2,592 |
| 525,986 | 525,987 | 525,986 | 5313 | 3³·7·11²·23 | 2·181·1453 | 261,360 |
| 7,378,371 | 7,378,371 | 7,378,372 | 3003 | 3⁴·7²·11·13² | 2²·31·157·379 | 3,538,080 |

No new hits or solutions appear beyond O = 7,378,371 up to 10^85.

## Verification

Primary search: 9m42s wall / 553 s CPU, peak RSS 4.4 MB.  Independent base-3
band search: 2m27s wall / 146 s CPU, peak RSS 4.9 MB.  Verifier: 1.56 s.

Run `python3 independent_verification/verify.py`; its log is
`logs/verify.log` and ends with `RESULT: ALL CHECKS PASSED`.  It checks:

- the exact radical classification (ω ≤ 3 and ω(O)=4, 5 ∤ O) and the
  infinite 5 | O family;
- independent lattice counts at 10^80 (17,487,294) and 10^85 (22,409,021),
  matching the primary solver, the independent band solver, and the
  published `out_a.json`/`out_b.json` counts at 10^80;
- every hit of both solvers by exact factorization, φ comparison, and the
  radical-kernel bijection Su − Rv = 1;
- the independent base-3 band search over (10^80,10^85]: 4,921,727 tested
  candidates, 0 hits;
- the OEIS A001274 b-file prefix: enumerating all six radicals up to 10^15
  recovers exactly {5186,5187,525986,7378371}.

## Limitations / not checked

- Finite computation only: no statement about infinitude or about n outside
  the searched bounds.  This does not settle Erdős problem #1003.
- The ω(O) ≤ 3 frontier (claimed through 10^200) and the 5 | O, ω(O)=4 branch
  are **not** searched here.  The 5 | O, ω=4 branch has infinitely many
  admissible radicals and needs a different parametrised treatment.
- The primary and independent searches check the necessary smooth-Fermat
  criterion; exactness for the finite range rests on the exhaustive
  enumeration, whose candidate counts are independently verified, plus exact
  factorization of all hits.  Only the 10^80→10^85 extension is exhaustively
  cross-checked by a second implementation; the ≤10^80 part is also freshly
  recomputed by the primary but its base-3 cross-check is not repeated below
  10^80 (the published 10^80 list and the OEIS 10^15 prefix are matched).
- The two original gudrtb searches to 10^200/10^80 were not repeated in their
  full claimed range (10^200 is outside this package's scope); our own
  searches cover ω(O)=4, 5 ∤ O through 10^85.

## Files

- `code/search1003.cpp` — primary exhaustive base-2 solver
- `code/make_results.py` — builds tables/summary from solver JSONs
- `independent_verification/search_band.cpp` — independent base-3 band solver
- `independent_verification/verify.py` — independent verifier
- `results/primary_1e85.json`, `results/independent_band_80_85.json` — raw outputs
- `results/radicals.tsv`, `results/hits.tsv`, `results/solutions.tsv`,
  `results/summary.json` — tables and certificates
- `results/oeis_b001274.txt`, `results/reference_gudrtb_out_a.json`,
  `results/reference_gudrtb_out_b.json` — comparison data
- `logs/` — source snapshots, commands, run logs, verification log
- `body.txt`, `manifest.sha256`

## Novelty

The exact restricted list for ω(O)=4, 5 ∤ O is extended from O ≤ 10^80 to
O ≤ 10^85 (new candidate range 4,921,727 vectors), with two fresh
implementations and an independent verifier; the previous 10^80 search
(which the EPAD review did not rerun) is also independently recomputed.  No
new solution exists in the extended range; the solution set remains
{5186, 5187, 525986, 7378371}.  Claim level: partial computational extension.
