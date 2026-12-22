# Erdős #132: an exact interval-narrowing prune for the lens engine

Tags: **PROBADO** (proof in this document), **EXACTO** (exact integer
arithmetic, reproducible with `sh run.sh`), **LITERATURA** (quoted input, not
verified here), **CONDICIONAL** (depends on a LITERATURA input), **ABIERTO**
(not known).

## 0. Claim in one paragraph

I added to the lens branch-and-bound engine of `../window` / `../window_close`
(`lensc3.c`) a new necessary-condition prune: **exact interval narrowing by
class equalities** (section 1), plus three smaller prunes (two circles,
pentagon rigidity, 3-class clique; section 2).  On a random sample of 300
`(12,6)` gauge orbits the new engine uses **2.17x fewer nodes** than the
previous one (4 855 042 -> 2 238 462) and, on its own, **decides the 128
`(10,5)` cases that the previous engine left undecided**.  Even so the complete
`(12,6)` sweep stays out of reach: `21 539 758` orbits x `7 462` nodes =
`1.61e11` nodes, i.e. **1.5-3.5 days on 16 cores**, so no `(12,6)` certificate
is delivered here; the exact obstacle is quantified in section 5.

## 1. The new prune: exact interval narrowing  [PROBADO]

### Setting

`A = (0,0)`, `B = (1,0)` is the (unique) diametral pair; the other `n = 2k-2`
points are items `(i,j,s)` with `|PA|^2 = u_i`, `|PB|^2 = u_j`,
`s = sign(y)`, and `0 < u_0,...,u_{k-2} < 1` are the remaining squared classes
(`k-1` of them).  A box is a product of intervals `X = prod_t U_t`.

For any two points `P,Q` of the configuration the engine computes, from `X`
and with outward rounding, an interval `I(P,Q)` with
`|PQ|^2 in I(P,Q)` for every choice of values in `X`.

### Lemma 1 (class narrowing)

Let `P,Q` be two points and suppose `I(P,Q)` meets exactly one class
interval, `U_s`.  Then every configuration whose class values lie in `X`
satisfies `u_s = |PQ|^2`; consequently

    X' = X with U_s replaced by U_s ∩ I(P,Q)

contains every solution of `X`.

*Proof.*  In a configuration `|PQ|^2` is a class value `u_t` (or the diameter,
which is a separate class when it is admitted), and `u_t in U_t`.  Since
`|PQ|^2 in I(P,Q)`, the interval `I(P,Q)` meets `U_t`, hence `t = s`.  Then
`u_s = |PQ|^2 in I(P,Q)` as well.  All other variables keep their intervals,
so every solution of `X` is a solution of `X'`.  ∎

### Lemma 2 (fixpoint, soundness of the search)

Iterating Lemma 1 (sequentially, using the narrowed interval for later pairs
of the same round) terminates after finitely many rounds with a box
`X* ⊆ X`.  Every solution of `X` is a solution of `X*`.  If for some pair
`I(P,Q)` meets no class interval, `X*` contains no solution and is discarded.
Splitting `X*` and recursing preserves completeness.

*Proof.*  Each round either narrows some `U_t` strictly or stops; the
intervals are finite sets of fixed-point numbers, so the process terminates.
Containment is Lemma 1 by induction.  For the last part: a solution has
`|PQ|^2 = u_t in U_t ∩ I(P,Q)` for some `t`, so empty intersections for all
`t` exclude it.  The branch-and-bound splits `X*` into two sub-boxes whose
union is `X*`, so no solution is lost.  ∎

### Implementation notes

`narrow_pass` (`patch1.py`, fixed by `patch4.py`) runs at the beginning of
every node, before all other prunes, and writes the narrowed box back, so the
subdivision continues from `X*`.  Within one round the point positions are
computed once from the box at the start of the round; this is sound because a
narrowed box is a subset of the old one and the position formulas are
inclusion-monotone (a solution of `X'` is a solution of `X`, whose positions
lie in the old intervals).  The optional extra class `[D,D]`
(odd-length / `forbid_unit = 0` searches) is treated as a class that can be
met but is never narrowed; `forbid_unit` is respected.  All arithmetic is the
engine's exact signed-`__int128` fixed point with denominator `2^60` and
outward rounding.

## 2. Other prunes added  [PROBADO / EXACTO / LITERATURA]

* **CIRC2 (two circles, generalised) [PROBADO].**  For distinct points `a,b`
  and classes `t1,t2`, every point `c` with `poss(a,c) <= {t1}` and
  `poss(b,c) <= {t2}` satisfies `|ca|^2 = u_t1`, `|cb|^2 = u_t2`, i.e. lies on
  the intersection of two fixed circles: at most 2 such points.  The previous
  engine only checked `t1 = t2`.  Measured effect: 1.04x, negligible.
* **PENT (pentagon rigidity) [EXACTO, from Theorem C of `../structural`].**
  The only planar 5-point set with at most 2 distinct distances is the
  regular pentagon (`../structural/scripts/two_distance.py`, exhaustive exact
  check): 5 sides and 5 diagonals, ratio `phi^2 = (3+sqrt5)/2`.  If 5 lens
  points have every mutual distance forced into one `{t1,t2}`, then both class
  counts must be `>= 5` and, with the exact rational brackets
  `2.618 < phi^2 < 2.619`, the intervals must allow `u_t2/u_t1 = phi^2`.
  Measured: fires on 30 080 five-cliques in the 300-orbit sample and kills
  7 410 boxes; alone it does not decide the degenerate-corner orbit (section
  4) but it contributes there.
* **CLQ3 (3-class clique) [LITERATURA: g(3) = 7].**  8 points with every
  mutual distance forced into one triple of classes would be 8 planar points
  with at most 3 distances, impossible since `g(3) = 7` (Erdős-Fishburn; the
  same input already used by `../n8` and `../n9`).  It is the prune that
  decides the degenerate-corner cases (section 4).  This prune is
  **CONDICIONAL** on the literature value.

## 3. Measurements  [EXACTO]

All runs: target profile `(1,13,13,13,13,13)` (5 lens classes of 13 pairs),
`cap = 200000`, `eps_bits = 40`, exact fixed point.  The 300 orbits are a
uniform random 300 of the 4 999 distinct orbits obtained by exact canonical
dedup of 5 000 random label subsets (most orbits have all 480 representatives,
so the sample is essentially uniform over orbits).

| run | cases | nodes | nodes/case | survivors | capped |
|---|---|---|---|---|---|
| base, `cases_k6_random.txt` | 50 | 979 518 | 19 590 | 0 | 0 |
| + NARROW | 50 | **456 380** | **9 128** | 0 | 0 |
| base, `sample300.txt` | 300 | 4 855 042 | 16 183 | 0 | 0 |
| + NARROW | 300 | **2 238 462** | **7 462** | 0 | 0 |
| + NARROW + PENT + CLQ3 | 300 | **2 218 690** | **7 396** | 0 | 0 |

Reduction: **2.15x** (50 raw cases), **2.17x** (300 orbits).  PENT and CLQ3 add
only 0.9% on average but decide the degenerate corner (section 4).

## 4. Controls and cross-checks  [EXACTO]

Positive controls (a real configuration must survive, exit code 2):

    glued equilateral triangles (k=2,n=4)    SURVIVOR survivors=2   nodes=189
    regular octagon (k=4,n=8, extra class)   SURVIVOR survivors=9   nodes=1839

Decided searches that must stay decided:

    k=3, covering set (23 cases)             1 345 nodes, 0 survivors
    k=4, covering set (3 372 cases)          908 532 nodes, 0 survivors
    (10,5), the 128 undecided cases          220 884 nodes, 0 survivors, 0 capped

The last line is the strongest validation: the 128 cases that the previous
engine could not decide (61 capped, 67 survivor, see
`../window_close/README.md`) are all decided by **NARROW alone**, without the
two-class clique and without any literature input.

**The degenerate corner.**  `case298.txt` is one orbit representative with
survivor boxes at `u -> (1,1,0,0,0)` up to class permutation (two classes
collapse to 1, three to 0, so points collapse onto `A` and `B`).  At
`eps_bits = 52`:

| engine | nodes | survivors |
|---|---|---|
| base | 82 495 | 142 |
| + NARROW | 36 135 | 85 |
| + NARROW + PENT + CLQ3 | 11 951 | **0** |

The same phenomenon is documented at `(10,5)` in `../window_close/README.md`.
Such orbits exist (roughly `1/300` in an earlier sample), so a `(12,6)` sweep
would need CLQ3 (or an equivalent exact argument) to have no undecided cases.

## 5. Cost extrapolation and the exact obstacle  [EXACTO sample / estimate]

With NARROW, the 300-orbit sample costs `7 462` nodes per orbit:

    21 539 758 orbits x 7 462 nodes = 1.61e11 nodes.

Measured throughput on 16 cores: `2.24e6 / 4.2 s = 0.53e6` nodes/s (short
run, including start-up); the single-core rate is `0.09e6` nodes/s, so
`1.2e6` nodes/s is a realistic long-run value.  Hence

    1.61e11 / 1.2e6 ~ 1.3e5 s ~ 37 h      (optimistic)
    1.61e11 / 0.53e6 ~ 3.0e5 s ~ 84 h     (measured rate)

i.e. **1.5-3.5 days on 16 cores for `(12,6)` with the new prune** (base
engine, same sample: `3.49e11` nodes, 3-7 days).  This is not "< a few hours",
so the full sweep was **not** launched and no `(12,6)` certificate is claimed.

Three further obstacles for a sweep, all measured or exact:

1. Without CLQ3 some orbits stay undecided at `2^-40` and even `2^-52`
   (degenerate corner, section 4), and CLQ3 is CONDICIONAL on `g(3) = 7`.
2. The `21 539 758` orbit representatives are not stored in the repository
   (only the Burnside count, `../window`); a sweep also needs an exact orbit
   enumeration.
3. The sample is random: the mean `7 462` nodes/orbit is an estimate, with a
   broad per-case distribution (in the 50-case sample: min 1, median 18 585,
   max 56 787).

## 6. What is NOT proved

* Nothing new is decided for `(12,6)`, `(11,5)` or `(13,6)`: they remain
  **ABIERTO**.  No counterexample and no impossibility is claimed for them.
* `g(3) = 7` (CLQ3) and Hopf-Pannwitz are LITERATURA inputs, not proved here.
  The pentagon input is EXACTO in `../structural`, not reproved here.
* The C engine is not formally verified.  Its trust base is the one of
  `../window_close` plus the two lemmas above and the controls of section 4.
* The 37-84 h extrapolation is an estimate from a 300-orbit sample, not a
  measurement of a full run.

## 7. Files and how to rerun

    sh run.sh        # builds everything and reproduces every number above

| file | content |
|---|---|
| `lensc_base.c` | copy of `../window_close/lensc3.c` (reference engine) |
| `patch1.py` | `lensc_base.c` -> `lensc4.c` (NARROW, CIRC2) |
| `patch4.py` | fixes `narrow_pass` (extra class, `forbid_unit`) |
| `patch2.py` | `lensc4.c` -> `lensc5.c` (PENT, CLQ3) |
| `run.sh` | build + all measurements -> `logs/` |
| `gensample.py` | the 5 000 random label subsets |
| `case298.txt` | a degenerate-corner orbit representative |

`logs/run.log` holds the complete output; `lensc4.c` and `lensc5.c` are
generated.  No file outside this directory was modified.

## 8. Negative result: ordering the classes does not help

A natural alternative is to fix the ordering `u_0 < ... < u_4` and sweep the
`S_5` orbit of the case (the same gauge, consumed differently).  Measured on 3
orbits: the mean ordered search costs `2 091` nodes, and `30` searches per
orbit (after the `A<->B` / mirror quotient) give `62 743` nodes, **worse** than
the `19 590` nodes of the full-cube search.  Reason: the full-cube search
shares the top of the tree among all orderings, and the ordered search prunes
only ~10x better per simplex, not 120x.  The current scheme is kept.

---

**One sentence.** Exact interval narrowing is a new, proved necessary
condition that cuts the `(12,6)` lens search by 2.17x and decides the last 128
`(10,5)` cases by itself, but the full `(12,6)` sweep would still need
`1.61e11` nodes (1.5-3.5 days on 16 cores), so it is documented as an
obstacle, not delivered as a certificate.
