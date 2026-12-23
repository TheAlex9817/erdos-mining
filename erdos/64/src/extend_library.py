#!/usr/bin/env python3
"""extend_library.py -- extend the #64 piece library to a larger vertex count.

Streams geng output, rejects almost everything with a bitmask C4 test, and
only then runs the exact cycle check and port canonicalization.  Pieces are
graphs with no cycle of power-of-two length (up to their size) and at most
three vertices whose lifted degree can be < 3 (those must be ports).

Usage: python3 extend_library.py MAXN LIB_IN LIB_OUT
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness64 as H

def main():
    maxn, lib_in, lib_out = int(sys.argv[1]), sys.argv[2], sys.argv[3]
    lib = H.load_library(lib_in)
    seen = {p.key for p in lib}
    for nv in range(max(p.size for p in lib) + 1, maxn + 1):
        out = H.subprocess.run(["geng", "-q", "-c", "-d2", str(nv)],
                               capture_output=True, text=True)
        lines = [l for l in out.stdout.splitlines() if l.strip()]
        print(f"n={nv}: {len(lines)} connected graphs with min degree >= 2", flush=True)
        new = 0
        for li, line in enumerate(lines):
            g = H.read_g6(line)
            adj = [sum(1 << w for w in g.rows[v]) for v in range(g.n)]
            has_c4 = False
            for u in range(g.n):
                au = adj[u]
                for v in range(u + 1, g.n):
                    if (au & adj[v]).bit_count() >= 2:
                        has_c4 = True
                        break
                if has_c4:
                    break
            if has_c4:
                continue
            if H.piece_has_forbidden_cycle(g, nv):
                continue
            low = [v for v in range(g.n) if g.deg[v] < 3]
            if len(low) > 3:
                continue
            for a in range(g.n):
                for b in range(a, g.n):
                    for c in range(b, g.n):
                        ports = (a, b, c)
                        if not H.piece_valid(g, ports):
                            continue
                        p = H.Piece(g, ports)
                        if p.key in seen:
                            continue
                        seen.add(p.key)
                        lib.append(p)
                        new += 1
        print(f"n={nv}: {new} new pieces (total {len(lib)})", flush=True)
        H.save_library(lib, lib_out)

if __name__ == "__main__":
    main()
