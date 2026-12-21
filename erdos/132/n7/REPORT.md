# Erdős #132, n = 7: independent exact verification that two rare distances are forced

## Claim

Every set A of 7 points in the plane has at least two distances d with
1 <= m_A(d) <= 7 ("rare"), where m_A(d) is the number of pairs of A at
distance d.  Equivalently: no 7-point set has at most one rare distance.

This verification does **not** use the classification of 3-distance sets.
It uses only exact enumeration of metric colourings of K7, the exact
triangle-inequality cone, and the exact Gram condition of rank <= 2, all
with rational arithmetic (no tolerances).

## Certificate

### Profiles

A counterexample has at most one rare class, hence exactly one class with
<= 7 pairs and every other class with >= 8 pairs.  With k distances,
21 = r + sum(others) >= r + 8(k-1), r <= 7, so k <= 3.  `profiles_n7.py`
derives the complete list (20 profiles):

- k = 1: (21)                                        (0 rare classes)
- k = 2: (20,1) ... (14,7)                            (1 rare class)
         (13,8), (12,9), (11,10)                      (0 rare classes)
- k = 3: (10,10,1), (11,9,1), (12,8,1), (10,9,2), (11,8,2), (9,9,3),
         (10,8,3), (9,8,4), (8,8,5)                   (1 rare class)

The 7 profiles mandated by the task are **not** this list: (8,13), (9,12),
(10,11) have no rare class at all (excluded already by Hopf-Pannwitz, the
diameter is always rare) and 12 sharp profiles are missing from it.
`verify_n7.py` covers all 20, which is stronger than requested.

### Method and why every prune is sound

For a profile, colourings of the 21 pairs of K7 with the given class sizes
are enumerated up to isomorphism.  Labels are unknown distances
0 < d1 < d2 < d3, normalised d1 = 1, x = d2²/d1², y = d3²/d1².

1. **Triangle cone (necessary).**  Each triangle satisfies side <= sum of
   the other two; in squared distances this is x > 1, (y > x), x <= 4,
   y <= 4, y <= 4x and, for a (d1,d2,d3) triangle, y <= x+1 or
   (y-x-1)² <= 4x.  Feasibility is decided exactly by Fourier-Motzkin
   elimination over Q with strictness flags.  Sound: a real configuration
   gives real values satisfying every constraint, and FM is exactly
   equivalent to existence of such values.
2. **Class count.**  A class with placed + remaining pairs <= 7 can never
   exceed 7 pairs, so it is certainly rare; two certainly-rare classes
   contradict "<= 1 rare class".  Pure arithmetic.
3. **Exact Gram test on every complete 5- or 6-point subset.**  With
   M_ij = s(0,i) + s(0,j) - s(i,j) (origin at vertex 0), a planar
   configuration has M positive semidefinite of rank <= 2.  PSD + rank <= 2
   is equivalent to (all 2x2 principal minors >= 0) and (all 3x3 principal
   minors = 0).  The ideal of the 3x3 minors is handled by a lex Groebner
   basis over Q (Buchberger); if it contains 1 the variety is empty and the
   colouring is not realisable.  Sound: every appended basis element is
   provably a combination of the generators, so 1 in the basis really means
   that no (x,y) kills all minors, while a real configuration would kill
   them all.
4. **Survivors at K7** are decided exactly: empty variety -> impossible;
   otherwise the elimination polynomials in x and in y are computed, their
   real roots are isolated by Sturm sequences, and each real point of the
   variety is checked.  Rational points are decided by direct exact
   evaluation; other points are certified with exact rational interval
   arithmetic against both lex bases.  A point is discarded only when the
   interval evaluation (which always contains the exact value) excludes
   every admissible value; a condition that is exactly zero is resolved by
   ideal membership.

The enumeration is complete: at every level the exact canonical form
(individualisation/refinement) removes isomorphic partial colourings and
the extensions under the label budget cover all colourings.  The engine is
cross-checked against the multinomial count and Burnside's lemma on K4/K5.

## Results

All 20 profiles: **no realisable colouring**.  Every K7 isomorphism class
surviving the prunes is decided infeasible; there is not one undecided
class and no feasible one.  (`final_run.log`, reproduced verbatim:)

```
profile=(21,)              orbits=     0 infeasible=     0 feasible=  0 unknown=  0 nodes=       5 levels=[1, 1, 1, 1, 1, 0, 0, 0]  0.0s
profile=(20, 1)            orbits=     0 infeasible=     0 feasible=  0 unknown=  0 nodes=       7 levels=[1, 1, 2, 2, 1, 0, 0, 0]  0.0s
profile=(19, 2)            orbits=     0 infeasible=     0 feasible=  0 unknown=  0 nodes=      11 levels=[1, 1, 2, 3, 3, 1, 0, 0]  0.1s
profile=(18, 3)            orbits=     0 infeasible=     0 feasible=  0 unknown=  0 nodes=      15 levels=[1, 1, 2, 4, 5, 2, 0, 0]  0.2s
profile=(17, 4)            orbits=     1 infeasible=     1 feasible=  0 unknown=  0 nodes=      19 levels=[1, 1, 2, 4, 6, 3, 1, 1]  0.4s
profile=(16, 5)            orbits=     3 infeasible=     3 feasible=  0 unknown=  0 nodes=      22 levels=[1, 1, 2, 4, 6, 4, 1, 3]  0.5s
profile=(15, 6)            orbits=     6 infeasible=     6 feasible=  0 unknown=  0 nodes=      27 levels=[1, 1, 2, 4, 6, 5, 2, 6]  0.6s
profile=(14, 7)            orbits=     7 infeasible=     7 feasible=  0 unknown=  0 nodes=      28 levels=[1, 1, 2, 4, 6, 5, 2, 7]  0.7s
profile=(8, 13)            orbits=     2 infeasible=     2 feasible=  0 unknown=  0 nodes=      22 levels=[1, 1, 2, 4, 6, 5, 1, 2]  0.6s
profile=(9, 12)            orbits=     3 infeasible=     3 feasible=  0 unknown=  0 nodes=      24 levels=[1, 1, 2, 4, 6, 5, 2, 3]  0.7s
profile=(10, 11)           orbits=     3 infeasible=     3 feasible=  0 unknown=  0 nodes=      24 levels=[1, 1, 2, 4, 6, 5, 2, 3]  0.7s
profile=(10, 10, 1)        orbits=    18 infeasible=    18 feasible=  0 unknown=  0 nodes=      83 levels=[1, 1, 3, 7, 25, 20, 8, 18]  10.7s
profile=(12, 8, 1)         orbits=    44 infeasible=    44 feasible=  0 unknown=  0 nodes=     110 levels=[1, 1, 3, 7, 25, 20, 9, 44]  10.8s
profile=(11, 9, 1)         orbits=    30 infeasible=    30 feasible=  0 unknown=  0 nodes=      96 levels=[1, 1, 3, 7, 25, 20, 9, 30]  10.9s
profile=(11, 8, 2)         orbits=   111 infeasible=   111 feasible=  0 unknown=  0 nodes=     235 levels=[1, 1, 3, 9, 43, 49, 18, 111]  37.9s
profile=(10, 9, 2)         orbits=    69 infeasible=    69 feasible=  0 unknown=  0 nodes=     189 levels=[1, 1, 3, 9, 43, 49, 14, 69]  38.2s
profile=(10, 8, 3)         orbits=   170 infeasible=   170 feasible=  0 unknown=  0 nodes=     340 levels=[1, 1, 3, 10, 57, 72, 26, 170]  80.1s
profile=(9, 9, 3)          orbits=   147 infeasible=   147 feasible=  0 unknown=  0 nodes=     317 levels=[1, 1, 3, 10, 57, 72, 26, 147]  81.6s
profile=(9, 8, 4)          orbits=   297 infeasible=   297 feasible=  0 unknown=  0 nodes=     507 levels=[1, 1, 3, 10, 63, 88, 44, 297]  124.0s
profile=(8, 8, 5)          orbits=   545 infeasible=   545 feasible=  0 unknown=  0 nodes=     771 levels=[1, 1, 3, 10, 65, 103, 43, 545]  167.7s
```

## How to re-run

```
cd erdos/132/n7
python3 profiles_n7.py
python3 test_exact.py && python3 test_enumeration.py && python3 test_orbits.py \
    && python3 test_canonical.py && python3 test_fm.py && python3 test_gram.py
python3 run_profile.py 21 20,1 19,2 18,3 17,4 16,5 15,6 14,7 8,13 9,12 10,11 \
    10,10,1 12,8,1 11,9,1 11,8,2 10,9,2 10,8,3 9,9,3 9,8,4 8,8,5
```

## Adversarial checks performed

- The exact Fourier-Motzkin test was compared against rational sampling on
  500 random systems.  This **found two real bugs** (x >= 1 was encoded as
  x <= 1, and y >= x as y <= x); after the fix 0 of 500 systems disagree.
- The Gram decision was tested on the square, the regular pentagon, an
  equilateral triangle with its centre and a hexagon with its centre.  This
  **found a real bug** (the lex basis computed in swapped coordinates was
  evaluated in the original coordinates).  The same machinery now certifies
  the genuinely realisable hexagon + centre as `feasible` at the rational
  point (x,y) = (3,4), so it is not biased towards "infeasible".
- The first attempt used "gcd of the 3x3 minors" to detect impossibility;
  the 6-point hexagon + centre showed that coprime polynomials can share
  isolated points, so emptiness is now decided by Groebner bases.
- The enumeration was checked against the multinomial count and Burnside's
  lemma for K4/K5.
- The result does not pass through a benign reason: for (8,8,5), 577
  isomorphism classes survive every combinatorial prune and all of them
  are decided infeasible by the exact PSD/cone analysis.

## What is NOT proven

- Nothing about n != 7.
- The scripts are not formally verified: their correctness rests on the
  self-tests above.
- The Gram condition is only *necessary*; a non-empty variety is not by
  itself a contradiction, which is why survivors go through the point
  analysis and why any undecided class would have been reported (there is
  none in the final run).
- "feasible" verdicts (none occurred in the profiles) are not certified to
  come from an actual point configuration; only negative verdicts are
  certified.

## One-sentence summary

Enumerating every metric colouring of K7 compatible with the 20 possible
multiplicity profiles of a counterexample, and discarding each one with the
exact triangle cone and the exact rank-<=2 Gram condition (Groebner bases
over Q), no realisable isomorphism class remains: every 7-point set in the
plane has at least 2 rare distances.
