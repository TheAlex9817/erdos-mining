#!/usr/bin/env python3
"""Check the canonical-augmentation orbit search against Burnside on K4/K5."""
import enumerate_n7 as E


def configure(n):
    E.N = n
    E.EDGES = [(j, i) for i in range(1, n) for j in range(i)]
    E.EIDX = {e: t for t, e in enumerate(E.EDGES)}
    E.TRIANGLES = [(a, b, c) for c in range(2, n) for b in range(1, c) for a in range(b)]


ok = True
for n, prof in [(4, (3, 2, 1)), (4, (2, 2, 2)), (5, (4, 4, 2)), (5, (5, 3, 2)), (5, (4, 3, 3))]:
    configure(n)
    res = E.search_orbits(prof, collect=True, use_class=False)
    got = len(set(E.dedupe(res["survivors"])))
    raw = len(res["survivors"])
    b = E.burnside_labelled_orbits(prof)
    good = got == b
    ok &= good
    print(f"K{n} {prof}: survivors_raw={raw} orbits={got} burnside={b} {'OK' if good else 'MISMATCH'}")
print("ALL OK" if ok else "FAILURES")
