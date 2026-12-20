# Erdős #132 mining session 1

Question: for n points in the plane, must there be at least two distances occurring
at least once but between at most n pairs ("rare" distances)?
A diameter is always rare (Hopf–Pannwitz: m(diam) ≤ n), so the question is whether
a second rare class is forced.

## Engines built

- `search132.py` — exact exhaustive DFS over integer grids. All arithmetic exact
  (squared distances are integers). Prunes are sound:
  1. distinct-distance budget K = floor((C(n,2)-1)/(n+1)) + 1 (a counterexample has
     one rare class, all others ≥ n+1);
  2. profile-feasibility: a class that cannot exceed n even after receiving every
     remaining pair is definitely rare, so two such classes prune the branch;
  3. best-known-bound prune for the minimization mode.
- `profiles132.py` — exact arithmetic of forced profiles for a counterexample.
- `families132.py` — exact rare counts for structured families.

## Results

### Exhaustive lattice search (no counterexample found)

Grid side g means points in [0,g]^2. "none" = no set with ≤ 1 rare distance.

| n | g=3 | g=4 | g=5 | g=6 | g=7 | g=8 |
|---|-----|-----|-----|-----|-----|-----|
| 4 | none | none | none | none | none | none |
| 5 | none | none | none | none | none | none |
| 6 | none | none | none | none | none | none |
| 7 | none | none | none | none | none | none |
| 8 | none | none | none | none | none | none |
| 9 | - | none | none | none | none | - |
| 10 | - | none | none | - | none | - |
| 11 | - | none | none | - | - | - |
| 12 | - | none | none | - | - | - |

Also, minimum rare counts over all n-subsets of the 5×5 grid (exact): n=5: 3,
n=6: 3, n=7: 3, n=8: 4. The n=4 counterexample (glued equilateral triangles) is not
lattice, as expected.

### Structured families (exact)

Rare count grows roughly like n/2 and never approaches 1:

- regular m-gon: rare = floor(m/2)  (all classes have multiplicity m or m/2 ≤ m)
- m-gon + centre: rare = floor(m/2) + 1
- a×b grids: 3×3 → 4 rare; 4×4 → 6; 5×5 → 9; 6×6 → 12; 8×8 → 20
- triangular lattice patches: side 5 → 9; side 6 → 13; side 7 → 17

## Structural bottleneck (exact, no external input)

If a counterexample has k distinct distances and one rare class, then

    C(n,2) = r + sum(non-rare) ≤ n + (k-1)(n+1)

so k ≤ kmax(n) = floor((C(n,2)-1)/(n+1)) + 1.  The widest-k profile is
(n+1,...,n+1,1) for even n and (n+1,...,n+1,n) for odd n.

Consequence: a counterexample must be a k-distance set with k close to maximal
(k ≈ n/2). Since g(k), the maximum size of a planar k-distance set, is finite,
n ≤ g(k) is required. Known in-session datapoint: g(3) = 7 (used by Marche for
n = 8). For n ≥ 14 this forces k ≥ 7 under g(6) = 13 (literature value to
re-check): the surviving cases are near-maximal k-distance sets, which are
classified only for small k.

Widest-k profiles by n:  n=7 (8,8,5); n=8 (9,9,9,1); n=9 (10,10,10,6);
n=10 (11,11,11,11,1); n=14 (15×6,1); n=15 (16×6,9).

## State of the art (from erdosproblems.com and forum, 2026)

- n=5,6: proved (Erdős–Fishburn). n=7: verified by two independent notes
  (Zeraoulia Jan 2026, Marche Jul 2026). n=8: reduced to profile {1,9,9,9}
  (Marche; Beller Lean claim; ienjoymath). n=9,10,13 unconditional and n=11,12
  conditional claims (Marche). Convex position: Clemen–Dumitrescu–Liu.
  General n: open; a claimed project states ≫ n^{1/32768}.
- Second question (must the count → ∞): open.

## Next targets

1. n=8 bottleneck {1,9,9,9}: enumerate 4-colourings of K8 with class sizes
   (1,9,9,9) up to isomorphism and test planar realizability algebraically
   (rank-2 Gram condition). This is the profile every source agrees is the crux.
2. n=9: same with 4 classes from the 81 profiles; needs the 9-point 4-distance
   classification or an independent enumeration.
3. Improve lattice evidence with a C implementation (larger grids, n ≤ 9).
