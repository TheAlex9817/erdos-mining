# Erdős #132, quantitative line: how many distances are rare?

**Status: mixed.** This note proves an elementary counting lemma, re-derives the
convex-position theorem of Clemen–Dumitrescu–Liu from their stated inputs, and
reduces the quantitative question "does the number of rare distances tend to
infinity?" in convex position to a threshold f(n) of Fishburn. It does **not**
prove that the number of rare distances tends to infinity; Section 6 states the
exact missing implication.

Everything below is tagged:

- **[PROVED]** rigorous derivation in this note;
- **[EXACT]** verified by integer/rational arithmetic in `scripts/`
  (see `CERTIFICATE.txt`);
- **[LIT]** literature input, quoted but not independently verified locally;
- **[CONDITIONAL]** depends on [LIT] or on an unproven statement;
- **[OPEN]** not known to me.

---

## 0. Summary

For an n-point set X ⊂ R² let m_X(d) be the number of pairs at distance d,
k = k(X) the number of realised distances and R = R(X) the number of *rare*
distances, 1 ≤ m_X(d) ≤ n. Since Σ_d m_X(d) = C(n,2), a set with k distances
and R rare ones satisfies

    R ≥ (k(n+1) − C(n,2)) / n .                                   (Lemma 1)

In convex position Altman's theorem gives k ≥ ⌊n/2⌋ [LIT], so Lemma 1 gives
R ≥ 1, and the boundary k = ⌊n/2⌋ is classified (Altman, Fishburn) [LIT]: there
every multiplicity is at most n, hence R = k ≥ ⌊n/2⌋. This re-derives the CDL
theorem that a convex n-gon has a second rare distance [LIT]. For k ≥ ⌊n/2⌋+s,
s ≥ 1, Lemma 1 improves to R ≥ s+1 (n odd) or R ≥ s+2 (n even).

The remaining window is k = ⌊n/2⌋ + s with s = O(1). On this window the count
is *exactly saturated*: for odd n = 2t+1 the profile

    (n+1, …, n+1, r1, r2)   with r1 + r2 = t + 2,  1 ≤ r1, r2 ≤ n

has k = t+1 and R = 2 exactly [EXACT]. So no argument using only
Σ m = C(n,2) can improve R ≥ 2 there. The only geometric input in the window
that I know is Fishburn's threshold f(n): every convex n-gon with at most
⌊n/2⌋ + f(n) distances is inscribed in a regular polygon [LIT]. If
f(n) → ∞ then R → ∞ (Theorem B). But f(n) → ∞ is open: only f(7) = 1,
f(8) = f(10) = 0 and upper bounds are known, and f is only *conjectured* to be
unbounded [LIT].

---

## 1. Definitions

X is a finite set of n points in the plane. D(X) = {|x−y| : x,y ∈ X, x ≠ y} is
the set of realised distances, k = |D(X)|. For d ∈ D(X), m(d) = m_X(d) is the
number of unordered pairs {x,y} with |x−y| = d. A distance is **rare** if
1 ≤ m(d) ≤ n; otherwise it is **popular** (m(d) ≥ n+1). R = R(X) is the number
of rare distances, N = N(X) = k − R the number of popular ones. X is in
**convex position** if every point of X is a vertex of its convex hull.

The questions of #132 are: (Q1) is R ≥ 2 always? (Q2) does R → ∞?

---

## 2. The elementary count [PROVED]

**Lemma 1.** For every n-point set X, R(X) ≥ (k(X)(n+1) − C(n,2)) / n.

*Proof.* Every rare class has m ≥ 1 and every popular class has m ≥ n+1, so

    C(n,2) = Σ_d m(d) ≥ R·1 + (k−R)(n+1) = k(n+1) − Rn .  ∎

**Corollary 2.** Write k = ⌊n/2⌋ + s with s ≥ 1.
If n = 2t then R ≥ s+2; if n = 2t+1 then R ≥ s+1.

*Proof.* Exact substitution: for n = 2t,

    (k(n+1) − C(n,2))/n = ((t+s)(2t+1) − t(2t−1))/(2t)
                        = 1 + s + s/(2t) > s+1,

so R ≥ s+2 as R is an integer; for n = 2t+1,

    (k(n+1) − C(n,2))/n = ((t+s)(2t+2) − t(2t+1))/(2t+1)
                        = s + (t+s)/(2t+1) > s,

so R ≥ s+1.  ∎

Both statements are checked by exact rational arithmetic for every
n ≤ 2000 and every s in `scripts/counting_certificate.py` [EXACT].

**Proposition 3 (the count is tight; no counting-only improvement).**
For odd n = 2t+1 and k = t+1 the profile
(n+1, …, n+1, r1, r2) with r1 + r2 = t+2 and 1 ≤ r1, r2 ≤ n has exactly k = t+1
classes, exactly R = 2 rare classes, and total C(n,2). Hence no argument that
uses only Σ m = C(n,2) and the rare/popular split can prove R ≥ 3 for odd n at
k = ⌊n/2⌋+1.

*Proof.* (t−1)(n+1) + t + 2 = (t−1)(2t+2) + t + 2 = 2t² + t = C(n,2).  ∎

Verified for every odd n ≤ 201, and the analogous even-n boundary profile
(n+1, …, n+1, n, 1, 1) with R = 3 for every even n ≤ 200 [EXACT].

Lemma 1 also reproduces the structural bound used earlier in this project: a set
with exactly one rare class has k ≤ ⌊(C(n,2)−1)/(n+1)⌋ + 1 [EXACT for n ≤ 200].

---

## 3. Inputs on convex position [LIT]

We use the following literature statements. They are quoted as inputs; only the
CDL statement was checked by me during this session (from the arXiv HTML of
v5), the others through CDL's paper and the summaries cited below.

**Hopf–Pannwitz [HP34].** In any n-point set the diameter occurs at most n
times.

**Altman [A63].** Every convex n-gon, n ≥ 3, determines at least ⌊n/2⌋ distinct
distances. For odd n, equality holds only for the regular n-gon.

**Altman–Fishburn equality classification [A63, F95].** For odd n the only
convex n-gon with exactly ⌊n/2⌋ distances is the regular n-gon; for even n ≥ 8
there are exactly two, the regular n-gon and the regular (n+1)-gon with one
vertex deleted; n = 4, 6 have finitely many extra classes. In every case each
distance occurs at most n times.

**Clemen–Dumitrescu–Liu [CDL25, Theorem 1.2].** For n ≥ 5 and X ⊂ R² convex
with |X| = n, it cannot happen that all distances except the diameter occur more
than n times. Equivalently, R(X) ≥ 2.

**Fishburn's threshold [F95, Proposition 1].** For n ≥ 7 let f(n) be the largest
integer such that every convex n-gon with at most ⌊n/2⌋ + f(n) distances has all
its vertices on a circle and among the vertices of a regular polygon. Known:
f(7) = 1, f(8) = f(10) = 0; upper bounds come from the interwoven polygons
A_{2N}; it is conjectured that f is unbounded.

**Lefmann–Thiele [LT95].** For convex X, Σ_d m_X(d)² = O(n³).

**Vesztergombi [V87].** For convex X the second largest distance has
multiplicity at most 4n/3.

I could not find, in these or in the material available to me, any statement
that bounds the *number* of distances of multiplicity > n in convex position.

---

## 4. What follows for the number of rare distances [PROVED from LIT]

**Theorem A (quantitative convex bound).** Let X be convex, n ≥ 5, k = ⌊n/2⌋+s.
Then

    R ≥ 2                                  (always),
    R ≥ s+1  if s ≥ 1 and n is odd,
    R ≥ s+2  if s ≥ 1 and n is even.

*Proof.* (i) k ≥ ⌊n/2⌋ by Altman. If k = ⌊n/2⌋ then the equality
classification gives R = k ≥ ⌊n/2⌋ ≥ 2 (n ≥ 5). If s ≥ 1 use Corollary 2:
for odd n, R ≥ s+1 ≥ 2; for even n, R ≥ s+2 ≥ 3.  ∎

Part (i) is precisely [CDL25, Theorem 1.2]; the derivation above is the one in
their Section 2.1, with the explicit constants of Lemma 1.

**Theorem B (threshold form).** Let n ≥ 7 and let f(n) be Fishburn's threshold.
For every convex n-gon X,

    R(X) ≥ min( ⌊n/2⌋ , f(n) + 2 ) .

Consequently, if f(n) → ∞ then R(X_n) → ∞ along every sequence of convex
n-gons.

*Proof.* If k ≤ ⌊n/2⌋ + f(n), X is inscribed in a regular polygon [F95]. On a
circle a chord length has at most two partners at each vertex (one on each
side), so m(d) ≤ n for every distance and R = k ≥ ⌊n/2⌋. Otherwise k ≥ ⌊n/2⌋ +
f(n) + 1, so s ≥ f(n)+1 and Theorem A gives R ≥ f(n)+2.  ∎

**Corollary C (what would suffice).** Any one of the following would prove
R → ∞ in convex position:

  (a) f(n) → ∞ (stronger than Fishburn's conjecture that f is unbounded);
  (b) N(X) ≤ c·s + C for fixed c < 1, C, where s = k − ⌊n/2⌋;
  (c) R(X) ≥ εn for some fixed ε > 0.

*Proof.* (a) is Theorem B. (b): R = k − N ≥ ⌊n/2⌋ + (1−c)s − C → ∞.
(c) is immediate.  ∎

---

## 5. Exact computations [EXACT]

All of the following is integer or rational arithmetic, see
`scripts/convex_families.py` and `scripts/enumerate_convex.py`.

**Regular families.** For 5 ≤ N ≤ 120, the regular N-gon has every
multiplicity ≤ N and R = k = ⌊N/2⌋; deleting one vertex gives every
multiplicity ≤ N−1 and R = k; adding the centre gives every multiplicity ≤ N+1,
except when 6 | N, where the circumradius coincides with the chord of step N/6
and that class has 2N pairs (e.g. N = 6: 12 pairs among n = 7 points).

**Cyclic sets.** For rational subsets of the unit circle of sizes 8, 12, 16 every
multiplicity is at most n. This is the general circle fact used in Theorem B.

**Triangular caps.** Take p = 0 in the triangular lattice Z[ω] and all lattice
points q with |q|² = r² and y(q) > 0. This set is convex (p is outside the hull
of the others). Exact data:

| r² | n | k | R | N | max multiplicity | max − n |
|------|---:|---:|---:|---:|---:|---:|
| 2401 | 11 | 15 | 14 | 1 | 15 | 4 |
| 117649 | 15 | 23 | 22 | 1 | 21 | 6 |
| 5764801 | 19 | 30 | 29 | 1 | 27 | 8 |
| 405769 | 31 | 81 | 80 | 1 | 45 | 14 |

So in convex position a distance **can** occur more than n times: the claim
"every distance is rare" is false, and any proof of R → ∞ must use more than
m(d) ≤ n. In these examples k is far above n/2, and R stays k−1.

**Exhaustive enumeration.** All n-subsets of the (g+1)×(g+1) grid in convex
position, 4 ≤ n ≤ 10, g ≤ 5 (e.g. 21745 convex octagons in the 5×5 grid):

    n=4:  min R = 2      n=7:  min R = 6
    n=5:  min R = 4      n=8:  min R = 6
    n=6:  min R = 5      n=9:  min R = 11
                         n=10: min R = 12

In every enumerated convex set the number N of popular classes is 0. Together
with the caps (N = 1) and the hexagon plus centre (N = 1), no convex example
with N ≥ 2 was found. This is evidence only; it is not a proof.

---

## 6. The exact obstruction [OPEN]

Write s = k − ⌊n/2⌋. The proven part gives R ≥ s+1 (odd n), R ≥ s+2 (even n),
and R = k when s = 0. Hence:

**(1) Bounded R forces the window.** If R ≤ T then s ≤ T−1, i.e.
k ≤ ⌊n/2⌋ + T − 1. So proving R → ∞ means proving that the window
k = ⌊n/2⌋ + O(1) cannot contain polygons with O(1) rare distances.

**(2) Counting is exactly saturated in the window.** For odd n and s = 1 the
profile of Proposition 3 has k = t+1, R = 2 and total C(n,2). All the identities
available to a counting argument hold for it. Therefore the window must be
closed by geometry, not by arithmetic.

**(3) The needed geometric input.** Since R = k − N, a bound
N ≤ (1−ε)s + C with ε > 0 would give R ≥ ⌊n/2⌋ + εs − C → ∞ (Corollary C(b)).
The trivial bound is N ≤ (n−1)/2 from Lemma 1; at s = O(1) it is larger than s
by a factor of order n. Equivalently, one needs R ≥ ⌊n/2⌋ − O(1).

**(4) The only known geometric input in the window** is Fishburn's
Proposition 1 [F95]: if k ≤ ⌊n/2⌋ + f(n) then all vertices lie among those of a
regular polygon, and then every multiplicity is ≤ n. Hence f(n) → ∞ would
suffice. What is actually known is f(7) = 1, f(8) = f(10) = 0 and upper bounds
from the interwoven polygons A_{2N} (Section 6 of [F95]); the exact upper bound
values are not reproduced here. Fishburn conjectures only that f is unbounded,
and even unboundedness would not give f(n) → ∞ for every n.

**(5) Smallest concrete gap.** For n = 7 and k = 4 the pair count allows R = 2,
while the classified convex heptagons with 4 distances have R = 4 (profiles
(6,6,6,3) for R_8−1 and (6,5,5,5) for the R_9−2 forms; exact profile computation
of `scripts/convex_families.py`, classification [LIT]). No classification of
convex n-gons with ⌊n/2⌋ + s distances exists for general s.

**(6) Why general point sets do not help.** In general position the best known
lower bound is k = Ω(n/log n) [GK15], below n/2, so Lemma 1 gives nothing beyond
the diameter; and k can be sublinear (integer grids), so no argument of this
form can work without convexity or another linear lower bound on k.

---

## 7. What is NOT proved here

- R → ∞, in convex position or in general. This is the second question of #132
  and remains open.
- R ≥ 3 for convex odd n (for even n Theorem A gives R ≥ 3 once s ≥ 1).
- f(n) → ∞, f(n) ≥ 1 for large n, N ≤ O(1), N ≤ (1−ε)s + C, or R ≥ εn.
- Any classification of convex n-gons with ⌊n/2⌋ + s distances, s ≥ 1.
- The literature inputs (Altman, Fishburn, CDL, Hopf–Pannwitz, Vesztergombi,
  Lefmann–Thiele, Guth–Katz) are quoted, not proved locally. During the session
  the CDL statements were read from the arXiv HTML of arXiv:2505.04283v5; the
  Fishburn facts were read through CDL and the erdosproblems.ai wiki card.
  Nothing from those papers is shipped in this directory.
- The exact numerical values of Fishburn's upper bounds on f(n).

---

## 8. Reproducing the certificate

    cd erdos/132/quantitative
    python3 scripts/run_all.py

runs every exact check (~15 s) and ends with `CERTIFICATE OK`. The saved output
is `CERTIFICATE.txt`. The exhaustive enumeration for n ≤ 12 on the 5×5 grid is

    python3 scripts/enumerate_convex.py 12 5        # ~2 min, output ENUM_12_5.txt

Individual pieces:

    python3 scripts/counting_certificate.py   # Lemma 1, Corollary 2, tightness
    python3 scripts/convex_families.py        # regular/cyclic/cap families
    python3 scripts/enumerate_convex.py 8 5   # exhaustive convex enumeration

---

## 9. Sources

- [HP34] H. Hopf, E. Pannwitz, Aufgabe Nr. 167, Jahresber. DMV 43 (1934) 114.
- [A63] E. Altman, On a problem of P. Erdős, Amer. Math. Monthly 70 (1963) 148–157.
- [V87] K. Vesztergombi, On large distances in planar sets, Discrete Math. 67 (1987) 191–198.
- [F95] P. Fishburn, Convex polygons with few intervertex distances, Comput. Geom. 5 (1995) 65–93.
- [LT95] H. Lefmann, T. Thiele, Point sets with distinct distances, Combinatorica 15 (1995) 379–408.
- [B05] P. Braß, W. Moser, J. Pach, Research Problems in Discrete Geometry, Springer 2005.
- [GK15] L. Guth, N. H. Katz, On the Erdős distinct distances problem in the plane, Ann. of Math. 181 (2015) 155–190.
- [CDL25] F. C. Clemen, A. Dumitrescu, D. Liu, On multiplicities of interpoint distances, arXiv:2505.04283 (v5, 3 Feb 2026).
- [B24] K. Bhowmick, A note on a problem of Erdős about rich distances, Studia Sci. Math. Hungar. 62 (2025) 89–94.

---

**One sentence.** In convex position the pair count plus Altman's theorem proves
two rare distances (CDL) and nothing more by counting alone; the quantitative
question reduces to ruling out the window k = ⌊n/2⌋ + O(1), which is exactly
Fishburn's open threshold f(n) → ∞.
