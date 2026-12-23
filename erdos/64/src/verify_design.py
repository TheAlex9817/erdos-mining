#!/usr/bin/env python3
"""verify_design.py -- independent, reproducible verification of a #64 design.

A design is stored as JSON: {base: graph6, assign: [[piece_index, [p0,p1,p2]], ...]}
where piece_index refers to a library file.

Checks performed:
  1. explicit lifted graph is simple and has minimum degree >= 3
  2. every piece has no cycle of power-of-two length
  3. exact sumsets: no crossing cycle has power-of-two length (harness64)
  4. exact spectrum from the design (harness64 design_counts)
  5. independent direct enumeration with the C checker up to --direct-max
     (brute force, no design argument)

Usage: python3 verify_design.py DESIGN.json LIB.json [--direct-max 32]
"""
import sys, os, json, subprocess, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness64 as H

HERE = os.path.dirname(os.path.abspath(__file__))
CC = os.path.join(HERE, "cyclecheck")

def build_explicit(base, assign):
    offs = []
    t = 0
    for p, _ in assign:
        offs.append(t)
        t += p.size
    edges = []
    for v in range(base.g.n):
        p, pm = assign[v]
        for ei, w in enumerate(base.inc[v]):
            if v < w:
                u = offs[v] + p.ports[pm[ei]]
                j = base.inc[w].index(v)
                p2, pm2 = assign[w]
                u2 = offs[w] + p2.ports[pm2[j]]
                edges.append((u, u2))
    for v in range(base.g.n):
        p, _ = assign[v]
        for x in range(p.size):
            for y in p.g.rows[x]:
                if x < y:
                    edges.append((offs[v] + x, offs[v] + y))
    return H.Graph(t, edges)

def main():
    design_file, lib_file = sys.argv[1], sys.argv[2]
    direct_max = 32
    if "--direct-max" in sys.argv:
        direct_max = int(sys.argv[sys.argv.index("--direct-max") + 1])
    powers = None
    if "--powers" in sys.argv:
        powers = set(int(x) for x in sys.argv[sys.argv.index("--powers") + 1].split(","))
    lib = H.load_library(lib_file)
    d = json.load(open(design_file))
    base = H.Base(H.read_g6(d["base"]))
    assign = [(lib[i], tuple(pm)) for i, pm in d["assign"]]

    print("== 1. explicit graph")
    g = build_explicit(base, assign)
    print(f"   n={g.n} m={sum(g.deg)//2} min_degree={min(g.deg)}")
    assert min(g.deg) >= 3, "min degree < 3"
    # simplicity
    es = [(u, v) for u in range(g.n) for v in g.rows[u] if u < v]
    assert len(es) == len(set(es)) and all(u != v for u, v in es)

    print("== 2. piece internal cycles")
    for i, (p, _) in enumerate(assign):
        bad = [L for L in p.cycles if H.is_power2(L) and L >= 4]
        assert not bad, (i, bad)
        print(f"   piece {i}: size {p.size} cycles {sorted(p.cycles)} ok")

    print("== 3. exact sumset check over all base cycles")
    ok, bad, maxlen = H.design_check(base, assign, powers=powers)
    print(f"   base cycles: {len(base.cycles)}; max possible cycle length: {maxlen}")
    print(f"   no power-of-two cycle: {ok}  bad={bad[:3]}")
    assert ok

    print("== 4. exact cycle spectrum (design counts)")
    dc = H.design_counts(base, assign)
    print(f"   total cycles: {sum(dc.values())}")
    print(f"   lengths: {sorted(dc)}")
    pset = powers if powers is not None else set(L for L in dc if H.is_power2(L) and L >= 4)
    forbidden = [L for L in dc if L in pset]
    print(f"   forbidden lengths present: {forbidden}")
    assert not forbidden

    print(f"== 5. independent direct enumeration up to {direct_max}")
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
        path = f.name
        f.write(f"{g.n} {len(es)}\n")
        for u, v in es:
            f.write(f"{u} {v}\n")
    try:
        r = subprocess.run([CC, "check", path,
                            ",".join(str(L) for L in range(3, direct_max + 1) if L not in dc or dc[L])],
                           capture_output=True, text=True)
        # compare counts per length from the C checker with design counts
        r2 = subprocess.run([CC, "count", path, str(direct_max)], capture_output=True, text=True)
        direct = {}
        for line in r2.stdout.splitlines():
            if line.startswith("len "):
                _, L, c = line.split()
                direct[int(L.rstrip(":"))] = int(c)
        design = {L: c for L, c in dc.items() if L <= direct_max}
        print("   direct == design counts:", direct == design)
        if direct != design:
            print("   direct:", direct)
            print("   design:", design)
            sys.exit(1)
    finally:
        os.unlink(path)
    print("ALL CHECKS PASSED")

if __name__ == "__main__":
    main()
