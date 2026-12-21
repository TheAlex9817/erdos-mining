# Erdős #132: the window n ≤ 13

Tags: **PROVED** (PROBADO, full argument), **EXACT** (EXACTO, exact
arithmetic checked by the scripts here), **LITERATURE** (LITERATURA,
quoted input), **CONDITIONAL** (CONDICIONAL), **OPEN** (ABIERTO).

## Claim and status

A distance class of a finite planar set `A` is **rare** when
`1 <= m_A(d) <= |A|`.  The diameter is always rare (Hopf-Pannwitz
[LITERATURE]), so a *counterexample* has exactly one rare class.  The
corrected reduction (`../structural_fix`) gives

    counterexample  =>  2k <= n <= g(k)      (k = #distance classes),

hence for `n <= 13` the open pairs are `(10,5), (11,5), (12,6), (13,6)`
[`(12,5)` is excluded in `../structural_fix`, CONDITIONAL on the
uniqueness of the 12-point 5-distance set; `n <= 9` is settled].

**All four pairs remain OPEN.**  This directory contributes:

* exact case counts for the even lens reduction (both sizes here);
* an exact C engine for the same branch and bound, ~150x faster per core, validated
  node-for-node against the Python engine at `k = 3, 4`;
* the full exact sweep at `(10,5)`: **111,821 of 111,949 orbits decided**
  (all pruned), 128 undecided cases (all examined survivor boxes sit at a
  degenerate boundary corner);
* the measured cost at `(10,5)` and `(12,6)`;
* the admissible-profile lists of `(11,5)` and `(13,6)` and their anchored
  case counts.

No counterexample is found.  No pair is declared impossible: a case is only
called impossible when its exact search is complete.

## 1. Exact lens case counts for even n = 2k  [EXACT]

For `n = 2k` the profile is forced: `(1, n+1, ..., n+1)` [PROVED,
`../structural_fix` P1].  Fix the unique diametral pair `A=(0,0)`, `B=(1,0)`.
The other `2k-2` points lie in the lens and are labelled `(i,j,s)`,
`|PA|^2 = u_i`, `|PB|^2 = u_j` (`i,j in 0..k-2`), `s` the mirror sign; a case
is a `(2k-2)`-subset of the `2(k-1)^2` labels and the gauge group
`S_{k-1} x (A<->B) x (mirror)` has order `4(k-1)!`.

| k | n | raw subsets | gauge orbits |
|---|---|-------------|--------------|
| 2 | 4 | 1 | 1 |
| 3 | 6 | 70 | 16 |
| 4 | 8 | 18 564 | 870 |
| 5 | 10 | 10 518 300 | **111 949** |
| 6 | 12 | 10 272 278 170 | **21 539 758** |

Reproduced by `counts.py` (its own Burnside implementation, exact integers)
and cross-checked against `lens.burnside_orbits` of the validated
`../structural_even` engine.  For `k = 5` the covering set of
`lens.enumerate_cases` has **970 582** cases and its exact canonical
deduplication (`lensc dedup 4`) yields exactly **111 949** orbits =
Burnside, so the covering set is complete and `orbits_k5.txt` is the exact
list of gauge classes.

## 2. (10,5) and (12,6)

### 2.1 Forced profile [PROVED]
`C(10,2) = 45 = 1 + 4*11`, `C(12,2) = 66 = 1 + 5*13`: the diameter has one
pair and every other class exactly `n+1` pairs.

### 2.2 (10,5): full exact sweep  [EXACT measurement; result OPEN]

Python engine (`lens.py`, the validated `../structural_even` code),
50 random covering-set representatives, `cap = 20000`, `eps_bits = 30`:

    233 874 nodes, 0 capped, 0 survivor cases, mean 5.22 s/case
    => 6.76 CPU-days single core, 10.1 hours on 16 cores

C engine (`lensc.c`, section 4), all 111 949 orbits, `cap = 200000`,
`eps_bits = 40`, 16 cores (`logs/full_k5.log`, `logs/full_k5_hp.log`):

| engine | nodes | capped | survivor cases | decided | time |
|---|---|---|---|---|---|
| baseline | 471 459 807 | 69 | 207 | 111 673 | 388 s |
| + Hopf-Pannwitz prune | 301 027 475 | 61 | 67 | **111 821** | 237 s |

The extra prune is a PROVED necessary condition: for the largest class
`t*`, applying Hopf-Pannwitz to the set minus `A`, to the set minus `B` and
to the lens points gives `a_t* >= 2`, `b_t* >= 2`, `c_t* <= n-2` and
`a_t* + b_t* >= 3`.

The 4 564 surviving boxes printed by the dump are all at the degenerate
corner `(u_0,u_1,u_2,u_3) ~ (1,1,0,0)` up to class permutation (4 558 lines
parse as that corner; the other 6 are interleaved output of concurrent
prints).  There two classes collapse to 0 and two to 1: points coalesce with
`A` and `B`.  Such boxes are not counterexamples, and no subdivision can
remove them: the necessary conditions hold in a whole neighbourhood of the
corner (they hold exactly in the limit), so the interval method cannot
decide them.  The 61 capped cases were not resolved further.

**Conclusion: (10,5) is not decided.**  No 10-point set with exactly one
rare distance is found, and none is excluded.

### 2.3 (12,6)  [EXACT count; cost ESTIMATE; OPEN]
21 539 758 orbits.  Measured on 50 random raw `k = 6` cases
(`cap = 200000`, `eps_bits = 40`, 16 cores): 986 032 nodes (19 721 per
case), 0 capped, 0 survivors, 1.2 s.  Extrapolation:
`21 539 758 x 19 721 ~ 4.25e11` nodes `~ 64` CPU-days `~ 4` days on 16 cores
(random raw cases are cheaper than average, so this is a lower-bound-style
estimate).  **Not run.**

## 3. (11,5) and (13,6): profiles and anchored cases

### 3.1 Admissible profiles [EXACT]
A counterexample with `n = 2k+1` has `m_D <= k+2` and every other class
`>= n+1` [PROVED, `../structural_fix` P2].  Two independent derivations in
`profiles.py` (constructive and brute-force over partitions) agree:

| (n,k) | profiles | m_D range |
|---|---|---|
| (11,5) | **27** | 1..7 |
| (13,6) | **42** | 1..8 |

This matches `../structural_fix/results/reduction.txt`.  The complete lists
are in `logs/profiles.log`.

### 3.2 Anchored case space [EXACT]
The `n = 9` pipeline (`../n9`) fixes a diameter pair `AB`, uses items
`(i,j,s)` over `k` labels (the last one is the diameter), cases of `n-2`
items and `q` = number of diameter incidences `<= k+1`:

| n | k | qmax | gauge group | anchored orbits |
|---|---|---|---|---|
| 9 | 4 | 5 | 24 | 129 313  (published, reproduced) |
| 11 | 5 | 6 | 96 | **25 301 183** |
| 13 | 6 | 7 | 480 | **6 247 808 710** |

`anchored_burnside.py` (Burnside with a `q` counter); it is validated by
reproducing the published 129 313 at `n = 9`.

### 3.3 What would be needed  [ESTIMATE, from the exact counts]
Each of the 27 / 42 profiles needs its own anchored search over all
compatible cases and all assignments of the profile entries to classes.
The completed `n = 9` search (16 profiles, 129 313 orbits) took about one
hour on 16 cores.  `(11,5)` has 196x the orbits and one more B&B dimension
(9 lens points, 45 pairs, vs 7 points, 21 pairs): weeks to months on 16
cores.  `(13,6)` has 48 000x the orbits and two more dimensions: thousands
of CPU-days.  A new prune or theorem (for instance a proof of
`m(d_2) <= n`) would be needed to change this picture.

## 4. The C engine and its validation  [EXACT]

`lensc.c` is a faithful port of `lens.py`: same fixed-point outward
rounding (denominator `2^60`), same prunes (unique diameter, pair/class
intersection, exact count matching, rigidity K4/common-neighbour, triangle
inequality), same split rule and stack order.  `dedup` additionally computes
the complete gauge canonical form, and `search` adds the Hopf-Pannwitz
prune above (`-DHP=0` disables it).

Validation (all in `logs/` and reproducible by `run_all.sh`):

* `k = 3`: **2 739 nodes**, 0 capped, 0 survivors -- exactly the Python
  certificate in `../structural_even`;
* `k = 4`: **2 504 874 nodes**, 0 capped, 0 survivors -- exactly the Python
  certificate;
* `dedup`: 16 / 870 / 111 949 orbits for `k = 3,4,5` = Burnside;
* planted positive controls that must survive: the glued equilateral
  triangles (`n = 4`) and the regular octagon (as a 4-distance set with the
  diameter class admitted) both survive.

The default `eps_bits = 40` boxes are width `2^-40`; every prune is monotone
under sub-boxes, so a finer subdivision can only prune more.

## 5. Certificate: files and exact commands

    cd erdos/132/window
    sh run_all.sh              # everything (about 12 minutes on 16 cores)

Individual commands:

    python3 counts.py             # exact orbit counts (Burnside)
    python3 profiles.py           # 1, 27, 192, 1, 42 profiles
    python3 anchored_burnside.py  # 129313, 25301183, 6247808710
    python3 selftest.py           # Python engine controls (octagon, polygons)
    python3 control_nonagon.py    # anchored nonagon control

    gcc -O3 -march=native -fopenmp -o lensc lensc.c
    python3 write_cases.py
    ./lensc dedup 4 cases_k5.txt orbits_k5.txt          # 970582 -> 111949
    ./lensc search cases_k4.txt 3 9 9 9 200000 40 1 -1 16 0
    ./lensc search orbits_k5.txt 4 11 11 11 11 200000 40 1 -1 16 0

Key outputs: `logs/counts.log`, `logs/profiles.log`,
`logs/anchored_burnside.log`, `logs/selftest.log`,
`logs/control_nonagon.log`, `logs/full_k5_hp.log`.

The transfers are checked: `cases_k3.txt`, `cases_k4.txt`, `cases_k5.txt`
come from `lens.enumerate_cases`, and the C dedup reproduces the Burnside
counts.

## 6. What is NOT proved

* **No pair of the window is decided.**  Nothing here proves or disproves a
  counterexample for `n >= 10`.
* `(10,5)`: 128 cases (61 capped, 67 survivor) are undecided; all examined
  survivor boxes are boundary-degenerate.  They are not resolved.
* `(12,6)`: not searched at all (only costed).
* `(11,5)`, `(13,6)`: not searched (only counted and costed).
* `g(1..6)` and Hopf-Pannwitz are LITERATURE inputs, not reproved here.
* The C engine is not formally verified: its trust rests on the exact
  arithmetic, the proved soundness of each prune, the node-for-node match
  with the Python engine at `k = 3, 4`, and the planted controls.
* The cost extrapolations are estimates, not measurements of the full runs.

## One-sentence summary

The window `n <= 13` stays open, but it is now quantified exactly: the lens
reductions have 111,949 and 21,539,758 orbits for `(10,5)` and `(12,6)`, the
`(10,5)` sweep exactly decides 111,821 of them with none solved and 128
degenerate boundary cases left, and the odd pairs `(11,5)`, `(13,6)` would
need 25,301,183 and 6,247,808,710 anchored cases respectively.
