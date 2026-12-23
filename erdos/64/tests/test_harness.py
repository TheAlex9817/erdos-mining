#!/usr/bin/env python3
"""Unit and end-to-end tests for harness64.py and cyclecheck.

Run from 64/:  python3 tests/test_harness.py
Requires ../src/cyclecheck built (make -C src).
"""
import sys, os, subprocess, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import harness64 as H

CC = os.path.join(os.path.dirname(__file__), "..", "src", "cyclecheck")
failures = []

def check(name, cond, detail=""):
    if cond:
        print(f"ok   {name}")
    else:
        print(f"FAIL {name} {detail}")
        failures.append(name)

def write_graph(g, path):
    edges = [(u, v) for u in range(g.n) for v in g.rows[u] if u < v]
    with open(path, "w") as f:
        f.write(f"{g.n} {len(edges)}\n")
        for u, v in edges:
            f.write(f"{u} {v}\n")

def direct_counts(g):
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
        path = f.name
    try:
        write_graph(g, path)
        out = subprocess.run([CC, "count", path, str(g.n)], capture_output=True, text=True)
        counts = {}
        for line in out.stdout.splitlines():
            if line.startswith("len "):
                _, L, c = line.split()
                counts[int(L.rstrip(":"))] = int(c)
        return counts
    finally:
        os.unlink(path)

# ---- basic cycle enumeration
k4 = H.Graph(4, [(0,1),(0,2),(0,3),(1,2),(1,3),(2,3)])
check("K4 cycle lengths", H.all_cycle_lengths(k4) == {3: 4, 4: 3}, H.all_cycle_lengths(k4))

petersen = H.read_g6("IheA@GUAo")
check("Petersen n", petersen.n == 10)
pc = H.all_cycle_lengths(petersen)
check("Petersen cycles 12+10+15+20", pc == {5: 12, 6: 10, 8: 15, 9: 20}, pc)

# ---- simple cycles of bases
b = H.Base(k4)
check("K4 base cycles", len(b.cycles) == 7, b.cycles)

# ---- pieces
lib4 = H.enumerate_pieces(4)
sizes = sorted(p.size for p in lib4)
print("pieces up to 4 vertices:", [(p.size, p.ports) for p in lib4])
check("piece enumeration has single vertex", any(p.size == 1 for p in lib4))
check("piece enumeration has triangle", any(p.size == 3 and p.g.deg == [2,2,2] for p in lib4))
check("no C4 piece", all(4 not in p.cycles for p in lib4))

# ---- end-to-end: design counts == direct counts
def e2e(name, base, assign):
    dc = H.design_counts(base, assign)
    # build explicit lifted graph
    n = sum(p.size for p, _ in assign)
    offs = []
    t = 0
    for p, _ in assign:
        offs.append(t); t += p.size
    edges = []
    for v in range(base.g.n):
        p, ports = assign[v]
        for i, w in enumerate(base.inc[v]):
            if v < w:
                # port vertex in piece v: ports[i] is a port label
                u = offs[v] + p.ports[ports[i]]
                j = base.inc[w].index(v)
                p2, ports2 = assign[w]
                u2 = offs[w] + p2.ports[ports2[j]]
                edges.append((u, u2))
    for v in range(base.g.n):
        p, _ = assign[v]
        for x in range(p.size):
            for y in p.g.rows[x]:
                if x < y:
                    edges.append((offs[v] + x, offs[v] + y))
    G = H.Graph(n, edges)
    d = direct_counts(G)
    m = {k: c for k, c in dc.items() if c}
    check(f"end-to-end counts {name}", d == m, f"\n direct={d}\n design={m}")

# K4 with single-vertex pieces: the lifted graph is K4
single = [p for p in lib4 if p.size == 1][0]
assign = [(single, (0,1,2)) for _ in range(4)]
e2e("K4 singles", H.Base(k4), assign)

# Petersen with single-vertex pieces: the lifted graph is Petersen
bp = H.Base(petersen)
assign = [(single, (0,1,2)) for _ in range(10)]
e2e("Petersen singles", bp, assign)

# cube with triangles
cube = H.read_g6("GQ@@?@_") if False else None
q3 = H.Graph(8, [(i, i ^ (1 << b)) for i in range(8) for b in range(3) if i < (i ^ (1 << b))])
bq = H.Base(q3)
tri = [p for p in lib4 if p.size == 3][0]
assign = [(tri, (0,1,2)) for _ in range(8)]
e2e("cube triangles", bq, assign)

# Petersen with triangle at one vertex, singles elsewhere
assign = [(single, (0,1,2)) for _ in range(10)]
assign[0] = (tri, (0,1,2))
e2e("Petersen 1 triangle", bp, assign)

print()
if failures:
    print("FAILURES:", failures)
    sys.exit(1)
print("all tests passed")
