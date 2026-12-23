**Problem.** Erdos #64 (Erdos-Gyarfas 1995, $1000): does every finite graph with minimum degree at least 3 contain a cycle of length $2^k$ for some $k \ge 2$?

**What this is.** No counterexample and no proof. Exact exclusions inside the design family, plus one exact value. The conjecture itself is untouched.

**Method.** A design replaces each vertex of a cubic base graph by a three-port piece. Every simple cycle of the lifted graph either lies inside one piece or projects to a simple base cycle: for a cycle C and piece P, C meets P in disjoint paths whose ends are exactly the used port edges, an even number (two per path), hence 0 or 2 with three ports; so the projection has all degrees 0 or 2. Therefore the crossing-cycle lengths over a base cycle T are exactly $|T| + \sum_{v \in T} S_v(a_v,b_v)$, where $S_v(a,b)$ is the exact set of simple path lengths between ports a,b in the piece at v, and every combination is realised. We compute exact sumsets as bitmasks; no interval or run assumption.

**Pieces.** Exhaustive enumeration with nauty geng: the complete library of valid connected three-port pieces (no internal $2^k$-cycle, ports covering every vertex whose lifted degree can drop below 3) has exactly 6 members through 10 vertices, of sizes 1, 3, 7, 7, 8, 8.

**Results** (exact SAT encoding, Cadical195; independently spot-checked by an exhaustive C DFS):
- avoid all powers of two: no design over any of the 112 connected cubic bases on at most 12 vertices;
- avoid {4,8,16,32}: no design at all (cap 108 exceeds the family maximum 96);
- avoid {4,...,64}: no design at all;
- avoid {4,8,16}: no design on 71 or fewer vertices over all 112 bases, and 72 is attained (Petersen base), matching the published record for a larger piece library;
- avoid {4,8}: exactly 24 vertices (explicit 24-vertex graph in the repo; Garcia's published lower bound is 24). That is the two-length variant; the three-length value stays open between 24 and 72.

**Controls.** The 72-vertex record graph (Tusar) was transcribed and split into its ten pieces over Petersen; the design-level exact count reproduces the published spectrum exactly: 5,777,632,791 cycles in total, 682,110 of length 32, 2,329,629 of length 64. Petersen gives 12+10+15+20 = 57 cycles. Design-level counts equal brute-force enumeration on several small designs.

**Reproduce.** gcc -O2 -o src/cyclecheck src/cyclecheck.c; python3 tests/test_harness.py; python-sat venv for src/sat64.py. Code, certificates and logs are in the linked directory.

**Not mine.** The 24 lower bound is Garcia's (arXiv:2609.04686); the 72-vertex record is Tusar's. All claims above are machine-checked, not human-checked.
