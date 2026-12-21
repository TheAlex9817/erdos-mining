# Erdos #132, n = 8: no 8-point set with distance profile {1,9,9,9}

## Claim

There is no set of 8 points in the plane whose distance multiplicities are
exactly 1, 9, 9, 9.  Together with the known reduction (see ../REPORT.md) this
settles the last open profile for n = 8: every set of 8 points determines at
least two "rare" distances (classes with 1 <= m(d) <= 8).

## Reduction (why the search is exhaustive)

1. Diameter.  By Hopf-Pannwitz the diameter of n points is attained at most n
   times.  Here n = 8 and the only class with multiplicity <= 8 is the class of
   size 1, so the diameter is attained exactly once: {A,B}.  Normalise
   A = (0,0), B = (1,0).
2. Every other point P lies in the lens |PA|,|PB| <= 1 and its distances to A
   and B lie in the three remaining classes s1,s2,s3 (the only 1-pair is AB).
3. With u = s1^2, v = s2^2, w = s3^2 one has P = (x, eps*h) with
   x = (u_i-u_j+1)/2 and h^2 = u_i-x^2, where (i,j) is the label of its two
   squared distances and eps the sign of its y-coordinate.  Two points with the
   same label are mirror images, so a label is used at most twice.  A *case* is
   a multiset of six items (i,j,eps), at most one per (i,j,eps).
4. There are 18564 = C(18,6) raw cases and 870 orbits under the 24-element
   gauge group (permutations of the three classes) x (A<->B) x (mirror).
   Burnside's lemma confirms 870 (see selftest.py).

## Decision procedure

For each orbit representative, branch and bound on (u,v,w) in the open cube
(0,1)^3 with exact fixed-point interval arithmetic (denominator 2^64, outward
rounding).  A box is discarded only when it provably contains no solution:

1. Pair/class intersection: some pair's squared-distance interval meets no
   class interval, or is exactly 0 (two points would coincide) or exactly 1
   (AB is the unique 1-pair).  All eight points are used: A and B are vertices
   with |AP|^2 = u_i, |BP|^2 = u_j exactly.
2. Count matching: the fifteen six-pair distances must be assignable to the
   three classes with the exact counts k_t = 9 - nA_t - nB_t.
3. Rigidity: in the graph of pairs forced into one class t (their interval
   meets only class t) four pairwise adjacent vertices are impossible (the
   plane has no four pairwise equidistant points) and every edge has at most
   two common neighbours (two circles meet in at most two points).
4. Triangle inequality on the distance intervals.
5. The box is subdivided until it is empty of solutions or smaller than
   2^-40; survivors would be reported.  None appear.

## Certificate

    python3 n8search.py 0 870 400000 40

Key output (certificate.log):

    cases with survivors: 0 elapsed ...

## How to re-run

    python3 selftest.py
    # PASS interval  - 20000 random interval trials
    # PASS matching  - 2000 random matching instances
    # PASS cases     - orbits=870, burnside=870, raw subsets=C(18,6)=18564
    # PASS octagon   - planted solution survives the same branch and bound
    # ALL PASS
    python3 n8search.py 0 870 400000 40

The octagon control is a positive test: the regular octagon (profile
{4,8,8,8}) with A,B an antipodal pair must NOT be pruned by the same code
(with target counts 8,8,8 and the diameter admitted as a fourth class), and it
is not.  Finer subdivision can only prune more (every prune is monotone under
sub-boxes), so eps_bits = 40 is not a tuning parameter of the result.

## What is NOT proved

- Nothing about n != 8: the general Erdos #132 question stays open.
- Hopf-Pannwitz is quoted as a classical theorem, not reproved here.
- The computation is not formalised in a proof assistant.  Its trust rests on
  the exactness of the arithmetic, the soundness of each prune (argued above),
  and the self-tests (including the planted positive control).

## Files

- n8core.py    - exact fixed-point interval arithmetic, case enumeration, gauge
- n8search.py  - branch and bound with the prunes, driver
- selftest.py  - interval/matching/case-count tests + planted octagon control
- certificate.log - output of the certificate run
- run.sh       - reproduces selftest + certificate in one command
- explore/     - exploratory material (numerical scan, Groebner experiments),
                 not part of the certificate

## Notes

- The search is deterministic: no random seeds and no floating point.
- Environment used: Python 3.15.2, no third-party packages.
- A numerical multistart search over the same 870 cases (explore/cases_num.py)
  also finds no configuration; it is supporting evidence only, not a proof.
