# Erdős #64 ($1000): exact design searches for power-of-two cycles

**Problem (Erdős–Gyárfás, 1995).** Does every finite graph with minimum degree
≥ 3 contain a cycle whose length is 2^k for some k ≥ 2?

**Result of this directory: no counterexample found; several exact exclusions
inside the design family are certified.** Nothing here proves or disproves
the conjecture. Details and reproduction below.

## Method: designs, made exact

A *design* replaces every vertex of a cubic base graph B by a small *piece*:
a connected graph with three port occurrences (ports may share a vertex), one
port per incident base edge. The lifted graph L has minimum degree ≥ 3 iff
deg_P(v) + (#ports at v) ≥ 3 for every piece vertex v.

**Lemma (exactness).** Every simple cycle of L either lies inside one piece,
or projects to a *simple* cycle of B. Moreover, for a base cycle T the set of
crossing-cycle lengths is exactly

    |T| + Σ_{v∈T} S_v(a_v, b_v)

where S_v(a,b) is the exact set of simple path lengths between ports a,b in
the piece at v, and any combination of choices is realised.

*Proof of the projection claim.* For a cycle C and a piece P, C∩P is a union
of disjoint paths. A path end is a vertex where C uses an edge outside P;
outside P those are exactly port edges, and each port edge is a single edge.
So the number of path ends in P equals the number of used port edges at P,
which is even (two per path); with three ports it is 0 or 2. Hence every
visited piece is entered and left exactly once and the projection of C has
all degrees 0 or 2, i.e. it is a simple cycle. The converse is immediate: one
port-to-port path per vertex of a simple base cycle closes up into a simple
cycle (paths in different pieces are disjoint, and each port edge is used
once). ∎

So a design is a counterexample iff every piece has no 2^k-cycle and every
base cycle's exact sumset avoids every 2^k up to the a-priori bound
(|B| + |B|·max S, or the largest in-piece cycle). The sumsets are computed as
bitmasks: no interval or run assumption.

**Pieces.** A piece must have no 2^k-cycle (for 2^k ≤ its size) and at most
three vertices whose lifted degree can be below 3 (those are ports).
Exhaustive enumeration with nauty `geng` gives the complete library of
connected pieces:

| vertices | 1 | 3 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|
| pieces | 1 | 1 | 2 | 2 | 0 | 0 |

The same six pieces (sizes 1, 3, 7, 7, 8, 8) serve up to 10 vertices.

**Bases.** All connected cubic graphs, enumerated by `geng`: 112 on at most
12 vertices (1 on 4, 2 on 6, 5 on 8, 19 on 10, 85 on 12), plus 509 on 14 and
4060 on 16 for the extended scan.

## Certified searches and results

Exact SAT encoding (`src/sat64.py`, Cadical195; prefix DP over each base
cycle, sound and complete) and an independent exhaustive C DFS
(`src/gen_search.py`).

| search | scope | result |
|---|---|---|
| avoid {4,8} | every base ≤ 12 vertices | **exactly 24 vertices** (attained on K4) |
| avoid {4,8,16} | every base ≤ 12 vertices | no design ≤ 71 vertices; 72 attained (Petersen) |
| avoid every 2^k | every base ≤ 12 vertices | no design at all |
| avoid {4,8,16,32} | every base ≤ 12 vertices | no design at all (cap 108 exceeds the family maximum 12·8 = 96) |
| avoid {4,…,64} | every base ≤ 12 vertices | no design at all (cap 108 > 96) |

The 72 floor matches the published record for a smaller piece set; here it
is certified for the complete library through 10 vertices. The {4,8} row is
an exact value: Garcia proved that every min-degree-3 graph on ≤ 23 vertices
has a 4- or 8-cycle, and `data/design_24_48.json` is a 24-vertex graph with
neither (`src/verify_design.py`, full certificate). That is the two-length
variant; the three-length value f (avoiding 4, 8 and 16) stays open between
24 and 72.

## Controls (all passed)

1. Petersen cycle spectrum: 12+10+15+20 = 57 cycles of lengths 5,6,8,9.
2. The 72-vertex record graph (edge list in `data/tusar72.txt`): 72 vertices,
   111 edges, min degree 3, six degree-4 vertices at 7,15,30,55,63,71; exact
   check finds no 4-, 8- or 16-cycle.
3. Its unique split into ten three-port pieces over Petersen was recovered,
   and the design-level exact count reproduces the published spectrum
   **exactly**: 5,777,632,791 cycles in total, 682,110 of length 32 and
   2,329,629 of length 64.
4. The design pipeline reproduces the published 72 record for {4,8,16}:
   UNSAT at cap 71, SAT at 72 with the same piece mix (one 3, three 7, six 8).
5. Design-level cycle counts equal direct brute-force counts on several
   designs (`tests/test_harness.py`).

## Reproduction

```sh
cd 64
gcc -O2 -o src/cyclecheck src/cyclecheck.c
python3 tests/test_harness.py                    # controls incl. 72-graph split
python3 src/split72.py                          # published spectrum reproduced
python3 -m venv /tmp/venv64 && /tmp/venv64/bin/pip install python-sat
PYTHONPATH=src /tmp/venv64/bin/python src/sat64.py   # small-base all-powers scan
```

Scripts: `src/harness64.py` (pieces, bases, exact sumsets, counts),
`src/sat64.py` (exact SAT), `src/extend_library.py`, `src/gen_search.py`
(independent C DFS), `src/split72.py`, `src/verify_design.py`,
`src/cyclecheck.c` (independent cycle checker).

## Limitations

- All exclusions are "for this recipe": they concern designs with three-port
  pieces over cubic bases. They do not lower the general lower bound (24,
  Garcia) or raise any record, and they say nothing about general graphs.
- The conjecture is untouched: no counterexample and no proof was found.
- Liu–Montgomery proved the conjecture for minimum degree above an absolute
  constant, so any counterexample must be sparse; this family lives there.

## Submission

A PARTIAL submission (the exact exclusions and the {4,8} exact value) was
prepared for erdosproblemaday.com/submit with consent. It was **not
accepted**: the POST returned HTTP 400 with the site's daily intake cap
notice. Not bypassed. Payload and response: `64/submission/`.
