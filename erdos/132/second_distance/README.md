# Erdős #132: the second largest distance -- H2 is FALSE for every n >= 4

Tags (as in `../structural_fix/README.md`):

- **PROVED** (PROBADO): complete argument in this document;
- **EXACT** (EXACTO): checked by exact arithmetic (integers, rationals or
  Q(sqrt 3)) in `scripts/`, reproducible with `sh scripts/run_all.sh`;
- **LITERATURE** (LITERATURA): quoted input, not verified here;
- **CONDITIONAL** (CONDICIONAL): depends on a LITERATURE input;
- **OPEN** (ABIERTO): not known.

## 0. Answer in one paragraph

The hypothesis **H2(n)**: *every planar n-point set has at most n pairs at
the second largest distance* (the one that, if proved for all n >= 6, would
settle Erdős #132) is **FALSE for every n >= 4** -- in particular already at
n = 6, not only at n = 4, 5 as previously recorded.  The 6-point set

    O=(0,0)  A=(1,0)  B=(1/2,r)  C=(r,1/2)  D=(0,1)  P=(1,1),   r = sqrt(3)/2

has, in increasing order of distance, the classes 2-sqrt3 (5 pairs),
1 (8 pairs), 2 (2 pairs): the second largest distance d_2 = 1 has **8 > 6**
pairs [EXACT].  Moreover every point X of the unit circle with rational
coordinates and angle in (30,60) degrees can be added: its only distance 1
goes to O, all its other distances are < 1, so each added point increases
m(d_2) by exactly 1 and n by 1.  Hence **m(d_2) = n + 2 for every n >= 6**
[PROVED], checked exactly for n = 6..12 [EXACT].  The route "prove
m(d_2) <= n for n >= 6" is therefore dead.  The quantitative replacement
**H2'(n): 3 m(d_2) <= 4 n** (Vesztergombi's 4n/3 bound is a theorem in
convex position [LITERATURE]) is attained at n = 6 by the example above,
holds in every exact family searched here, and is **OPEN** in general.
Note: H2' does *not* settle #132 (see section 5).

## 1. Definitions

For a finite set A of n points in the plane let d_1 < ... < d_k be the
realised distances and m_s = #{pairs of A at distance d_s}; d_k is the
diameter D and d_{k-1} = d_2 the second largest distance.  H2(n) is
m(d_2) <= n.  A class is rare when 1 <= m_s <= n.  A counterexample to
Erdős #132 (in the form used in `../structural_fix/`) is a set with exactly
one rare class; the diameter class is always rare (Hopf-Pannwitz).

## 2. The counterexamples to H2

### 2.1 n = 4, 5 (previously known)

    two unit triangles on an edge   n=4  profile [5, 1]      m(d2)=5 > 4
    two unit triangles at a vertex  n=5  profile [3, 6, 1]   m(d2)=6 > 5

[EXACT: `scripts/controls.py`, Q(sqrt 3).]

### 2.2 n = 6 (NEW)

    O=(0,0), A=(1,0), B=(1/2,r), C=(r,1/2), D=(0,1), P=(1,1),  r=sqrt(3)/2

    squared distances:  2-sqrt3 : 5 pairs   (A-C, B-C, B-D, B-P, C-P)
                        1       : 8 pairs   (O-A,O-B,O-C,O-D,A-B,A-P,C-D,D-P)
                        2       : 2 pairs   (O-P, A-D)

so d_2 = 1 has 8 pairs and 3 d_2 = 24 = 4 n: the example is exactly tight
for the 4n/3 bound [EXACT: `scripts/controls.py`, `scripts/h2_all_n.py`].

A second, independent n = 6 example: five consecutive vertices of a regular
18-gon plus its centre (n = 6) has profile [4, 3, 7, 1] in increasing
distance, so d_2 = 7 > 6 [EXACT: `scripts/polygons.py`, found by the
exhaustive scan of 18-gon + centre subsets].

### 2.3 Every n >= 6 (PROVED, EXACT for n = 6..12)

Add to the 6-point set any number of distinct points X on the unit circle
with rational coordinates and angle theta in (30,60) degrees, e.g.

    X(t) = ((1-t^2)/(1+t^2), 2t/(1+t^2))  with  t in Q,  theta = 2 arctan t.

**PROVED.**  For such X: |X-O| = 1.  Every other distance from X to the
base is < 1: the other base points have modulus 1 (A,B,C,D) or sqrt2 (P);
X is at angular distance < 60 degrees from each vertex, so
|X-vertex| = 2 sin(delta/2) < 1; |X-P|^2 = 3-2 sqrt2 cos(45-theta) < 1 since
|45-theta| < 45; and |X-Q| < 1 for Q=(1/2,1/2) directly.  Two added points
are < 60 degrees apart, so their distance is < 1.  Hence no new distance
lies in (1,2): the only class above 1 is still the diameter class (value 2)
and d_2 = 1 gains exactly one pair per added point:

    m(d_2) = 8 + (n-6) = n + 2 > n.

[EXACT for n = 6..12: `scripts/h2_all_n.py` builds the sets with rational /
Q(sqrt 3) coordinates and asserts "exactly one class above 1, m(d_2)=n+2"
for every n = 6..12; the proof above covers all n.]

## 3. Exact searches (what was scanned)

All searches are exact (integer or Q(sqrt 3) arithmetic, no floating
point).  "No failure" means no set with m(d_2) > n *in that family*; none
of these scans is exhaustive over all planar point sets.

| family | size | result |
|---|---|---|
| integer lattice subsets: 4x4, 5x5 grids and triangular patches r=2,3, n=6..12 | 14,663,065 subsets | no H2 failure; best m(d_2)-n = 0 |
| whole square grids 2..20, triangular patches 1..8, rectangles | -- | no H2 failure |
| regular N-gon subsets, N=12,18,20, n=6..12 | 1,128,318 subsets | no H2 failure |
| N-gon + centre subsets, N=12,18,20, n=5..12 | 1,153,182 subsets | one H2 failure at n=6 (18-gon + centre); none for n >= 7 |
| Q(sqrt 3) closure of the n=6 example | 66 sets | the example is maximal: no point can be added without a new distance strictly between d_2 and D |
| n=6, k<=3 exhaustive (exact Groebner/Gram) | 36 profiles | exactly one realisable colouring = the example; one variety undecided |
| n=7, k<=3 exhaustive (exact Groebner/Gram) | 91 profiles | no realisable colouring; 2 orbits of profile (1,10,10) undecided |

[EXACT: `scripts/families.py`, `scripts/polygons.py`, `scripts/closure.py`,
`scripts/relaxed_closure.py`, `scripts/h2_k23.py`.]

The n=6 exhaustive search over all ordered profiles with k <= 3 is a
positive control for the whole pipeline: it rediscovers the example
(profile (5,8,2), the unique feasible colouring) and rejects all other
profiles.  The lattice and polygon families above simply do not contain
the counterexamples, which is why the older lattice-only sweeps in
`../structural_fix/` reported "H2 holds" for n = 6, 7: negative evidence
is not proof.

## 4. H2' : 3 m(d_2) <= 4 n

- **LITERATURE**: for points in convex position, m(d_2) <= 4n/3
  (Vesztergombi 1987).
- **EXACT**: every family and every exhaustive scan above satisfies
  3 m(d_2) <= 4 n; the n=6 example attains equality (24 = 24).
- **OPEN** in general.  The best known ratio in this document is 4/3
  (n = 6); the n >= 6 family has ratio (n+2)/n -> 1.

## 5. Why H2' does NOT settle Erdős #132

A one-rare-class counterexample has every non-diameter class popular, i.e.
m >= n+1, and 4n/3 >= n+1 for every n >= 3: the 4n/3 bound never
contradicts m >= n+1.  Only m(d_2) <= n would (and it is false).  So H2'
is a natural extremal question, not a route to #132.

## 6. What is NOT proved

- The maximum of m(d_2) over n-point sets: **OPEN**.  Known: at least
  n+2 (all n >= 6, section 2.3) and at least 4n/3 at n=6; at most 4n/3 in
  convex position [LITERATURE].
- H2' in general: **OPEN**.
- The k<=3 searches are exhaustive only in k: for k >= 4 at n >= 7 no
  exhaustive classification exists here.
- The "unknown" varieties in the k<=3 runs are undecided.
- Hopf-Pannwitz and Vesztergombi are quoted, not reproved.
- The lattice/polygon/closure searches are not exhaustive over all point
  sets.

## 7. Certificates

    cd erdos/132/second_distance
    sh scripts/run_all.sh

runs everything (a few minutes) and writes `results/*.txt`.  Pure Python 3,
standard library only, no floating point.

| file | content |
|---|---|
| `scripts/exact_util.py` | exact arithmetic (Q(sqrt 3)), profiles, H2 test |
| `scripts/controls.py` | n=4,5,6 failures and the n=7 hexagon+centre control |
| `scripts/h2_all_n.py` | m(d_2)=n+2 for n=6..12 (the n >= 6 family) |
| `scripts/closure.py` | closure search in Q(sqrt 3)^2 |
| `scripts/relaxed_closure.py` | extension search keeping d_2 fixed |
| `scripts/polygons.py` | exhaustive N-gon (+centre) subset scans |
| `scripts/families.py` | lattice families and exhaustive subsets |
| `scripts/h2_k23.py` + `enumerate_6.py`, `enumerate_n7.py`, `gram.py`, `exact.py`, `groebner.py` | exhaustive k<=3 colouring search with the exact triangle cone and Gram test (from `../n7/`) |
| `scripts/run_all.sh` | driver |

Saved outputs: `results/*.txt`.

---

**One sentence.** H2 (m(d_2) <= n) is false for every n >= 4 -- exactly, with
m(d_2) = n+2 for all n >= 6 -- so the second-distance route to Erdős #132
is dead; the quantitative version 3 m(d_2) <= 4 n survives every exact
search here (tight at n=6) and remains open in general.
