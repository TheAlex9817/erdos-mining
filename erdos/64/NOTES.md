# NOTES -- working log for Erdos #64

L1 (original request, verbatim excerpt): "Target: Erdos #64 ($1000, falsifiable): does every finite graph with minimum degree at least 3 contain a cycle of length 2^k for some k >= 2 (i.e. length 4, 8, 16, ...)? ... Try constructions/search/CP-SAT/backtracking and exact cycle checks."

## Setup

- The design method of Garcia (window calculus) made exact: for a design
  (cubic base, three-port pieces), every simple cycle is either in-piece or
  projects to a *simple* base cycle, and the crossing lengths over a base
  cycle T are exactly |T| + sum of the exact path-length sets S_v(a,b).
  Exact sumsets as bitmasks; no interval/run assumption.
- Tools: nauty geng (installed), python-sat (Cadical195) in a venv.

## Controls (passed)

- Petersen cycle spectrum 12+10+15+20 = 57.
- 72-vertex graph (Tusar, edge list transcribed): 72 vertices, 111 edges,
  min degree 3, six degree-4 vertices at 7,15,30,55,63,71; no 4-, 8-, 16-cycle
  (direct exact check).
- Recovered its unique split into ten 3-port pieces over Petersen, and from
  the design re-derived the published spectrum EXACTLY:
  5,777,632,791 cycles total, 682,110 of length 32, 2,329,629 of length 64.
- Pipeline reproduces the published 72 record for avoiding {4,8,16}:
  UNSAT at cap 71, SAT at 72 (one 3, three 7, six 8-vertex pieces).

## Results

- Complete piece library with <= 9 vertices: 6 pieces (sizes 1,3,7,7,8,8).
- Avoiding ALL powers of two:
  - K4, cube, K33, Petersen bases: UNSAT (no design).
  - All 112 connected cubic bases on <= 12 vertices: UNSAT (332.9 s).
- Avoiding {4,8,16,32}: no design on any of the 112 bases with cap 108
  (max possible size 12*9=108).
- Avoiding {4,8,16,32,64}: scan running.
- Piece library with 10 vertices: enumeration running.

## Interpretation

The conjecture itself is untouched: no counterexample was found. The
exclusion statements are "for this recipe" (design family), in the style of
the project's own design searches. They do not lower the general lower
bound (24, Garcia) or raise any record unless a design beats 72 / 345 / 8360
vertices; see results above.

## Final results

- `{4,8}` exact value: a 24-vertex design on K4 (pieces 7,7,7,3) has no 4- or
  8-cycle; Garcia's published bound says none exists on <= 23 vertices.
  Certificate: data/design_24_48.json, checked by src/verify_design.py
  (exact sumset + direct enumeration agree on the whole spectrum).
- `{4,8,16}`: floor 72 over all 112 bases with the 6-piece library.
- All-powers: no design over any of the 112 bases; also none for {4,...,32}
  and {4,...,64} at cap 108 (the family maximum is 96).
- No counterexample to the conjecture was found; the conjecture is untouched.

## Submission

HTTP 400 on POST /submit: daily intake cap ("We're over the daily intake
cap."). Not bypassed. Payload kept in 64/submission/.
