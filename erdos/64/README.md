# Erdős #64 ($1000): cycles of length 2^k

**Problem.** Does every finite graph with minimum degree ≥ 3 contain a cycle
whose length is 2^k for some k ≥ 2? (Erdős–Gyárfás, 1995; open.)

**State of the art (erdosproblemaday.com, Dec 2026).**
- 72 vertices: first graph with min degree 3 and no cycle of length 4, 8 or 16
  (Tušar; Marszałek 73 the same day; independent 72 by Gonzalez).
- 345 vertices (370 cubic): no cycle of length 4, 8, 16 or 32 (Kawane).
- 8360 vertices (8564 cubic): no cycle of length 4, 8, 16, 32 or 64 (Kawane).
- General lower bound: every graph of min degree 3 on ≤ 23 vertices has a
  4- or 8-cycle (Garcia, arXiv:2609.04686).
- The full conjecture is untouched: all known examples have cycles of some
  power of two.

**Approach here.** The design method ("window calculus", Garcia) with an exact
search instead of a heuristic one:

- A *design* replaces each vertex of a cubic base graph by a small *piece*
  with three ports. The lifted graph has min degree 3 when
  deg_P(v) + #ports at v ≥ 3 for every piece vertex v.
- Every simple cycle of the lifted graph either lies in a piece or projects
  to a simple base cycle (proof: at each piece the number of used port edges
  is even, hence 0 or 2, so the projection has all degrees 0 or 2).
- Hence the set of crossing lengths over a base cycle T is exactly
  |T| + Σ_v S_v(a_v, b_v), where S_v(a,b) is the exact set of simple path
  lengths between ports a,b in the piece at v. We compute exact sumsets as
  bitmasks; no interval assumption.
- A design is a counterexample iff every piece has no 2^k-cycle and every
  base cycle's exact sumset avoids every 2^k (up to the a-priori bound).

**Pieces** are themselves graphs with no 2^k-cycle (for 2^k ≤ their size) and
at most three vertices of degree < 3. The complete library up to 10 vertices
has 6 pieces (1, 3, 7, 7, 8, 8 vertices), cached in `data/library10.json`.

**Code.**
- `src/cyclecheck.c` – exact simple-cycle detection/counting on an explicit
  graph (independent certificate checker).
- `src/harness64.py` – pieces, bases, exact design sumsets, counts, search.
- `src/sat64.py` – exact SAT encoding of the design problem.
- `tests/test_harness.py` – unit tests; the design-level exact cycle counts
  are checked against direct enumeration on several designs.

**Status / log.** See `NOTES.md` at the end of the session for results.
