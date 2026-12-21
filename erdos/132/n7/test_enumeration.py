#!/usr/bin/env python3
"""Cross-check the enumeration engine on K4 and K5.

For a small complete graph Kn the full labelled enumeration must equal the
multinomial  C(n,2)! / prod m_i!,  and after removing isomorphic copies it
must equal Burnside's count for labelled colourings.
"""
from math import factorial, comb
import enumerate_n7 as E


def configure(n):
    E.N = n
    E.EDGES = [(j, i) for i in range(1, n) for j in range(i)]
    E.EIDX = {e: t for t, e in enumerate(E.EDGES)}
    E.TRIANGLES = [(a, b, c) for c in range(2, n) for b in range(1, c) for a in range(b)]


def multinomial(profile, total):
    r = factorial(total)
    for m in profile:
        r //= factorial(m)
    return r


def check(n, profile):
    configure(n)
    total = comb(n, 2)
    assert sum(profile) == total
    st = E.search(profile, use_cone=False, use_class=False, collect=True)
    labelled = st["leaves"]
    expected = multinomial(profile, total)
    orbits = len(E.dedupe(st["survivors"]))
    b = E.burnside_labelled_orbits(profile)
    ok = (labelled == expected) and (orbits == b)
    print(f"K{n} profile={profile}: labelled={labelled} expected={expected} "
          f"orbits={orbits} burnside={b} {'OK' if ok else 'MISMATCH'}")
    return ok


if __name__ == "__main__":
    allok = True
    for n, prof in [(4, (3, 2, 1)), (4, (2, 2, 2)), (5, (4, 4, 2)), (5, (5, 3, 2)),
                    (5, (4, 3, 3)), (5, (6, 2, 2))]:
        allok &= check(n, prof)
    print("ALL OK" if allok else "FAILURES")
