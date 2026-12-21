#!/usr/bin/env python3
"""Level-by-level (BFS) orbit count of partial colourings for a profile.

Each level keeps the set of canonical forms; the traversal is the same
complete orbit enumeration as enumerate_n9.search_orbit but breadth first,
so the counts are exact for every level reached.
"""
import sys
import time
from math import comb
import enumerate_n9 as E


def bfs(profile, upto=6, use_class=True, use_cone=True, cap=None):
    k = len(profile)
    remaining = list(profile)
    placed = [0] * k
    colour = {}
    cons = []
    frontier = [dict(colour={}, remaining=tuple(remaining), placed=tuple(placed),
                    cons=())]
    counts = [1]
    t0 = time.time()
    for v in range(upto):
        nxt = {}
        for node in frontier:
            colour = node["colour"]
            remaining = list(node["remaining"])
            placed = list(node["placed"])
            cons = list(node["cons"])

            def place(j):
                if j == v:
                    rem_after = comb(E.N, 2) - comb(v + 1, 2)
                    if (not use_class) or E.class_feasible(placed, rem_after):
                        key = E.canonical_form(colour, v + 1)
                        if key not in nxt:
                            nxt[key] = dict(colour=dict(colour),
                                            remaining=tuple(remaining),
                                            placed=tuple(placed),
                                            cons=tuple(cons))
                    return
                e = (j, v)
                for lab in range(k):
                    if remaining[lab] == 0:
                        continue
                    remaining[lab] -= 1
                    placed[lab] += 1
                    colour[e] = lab
                    added = []
                    if use_cone:
                        for a in range(j):
                            e1, e2 = (a, j), (a, v)
                            if e1 in colour and e2 in colour:
                                added.extend(E.triangle_constraints(
                                    colour[e1], colour[e2], lab))
                    cons.extend(added)
                    if E.fm_feasible(cons):
                        place(j + 1)
                    if added:
                        del cons[-len(added):]
                    del colour[e]
                    placed[lab] -= 1
                    remaining[lab] += 1

            place(0)
        frontier = list(nxt.values())
        counts.append(len(frontier))
        print(f"  v={v+1} orbits={len(frontier)} {time.time()-t0:.1f}s", flush=True)
        if cap is not None and len(frontier) > cap:
            print("  cap reached", flush=True)
            break
    return counts


if __name__ == "__main__":
    p = tuple(int(t) for t in sys.argv[1].split(","))
    upto = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    cap = int(sys.argv[3]) if len(sys.argv) > 3 else None
    print("profile", p)
    bfs(p, upto, cap=cap)
