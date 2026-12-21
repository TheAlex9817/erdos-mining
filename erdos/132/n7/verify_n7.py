#!/usr/bin/env python3
"""Erdos #132, n = 7: verification driver.

For every multiplicity profile that a 7-point counterexample ("at most one
rare distance") could have, enumerate the metric colourings of K7 with that
profile up to isomorphism and prune with

  * the exact triangle-inequality cone (Fourier-Motzkin over Q),
  * the class-count condition (at most one class with <= 7 pairs),
  * the exact Gram test on every complete subset of 5 or 6 points
    (rank <= 2 and PSD is decided by an exact Groebner basis of the 3x3
     principal minors: empty variety => not realisable),

then decide every surviving 7-point colouring exactly (Gram test + cone).
"""
import sys
import time
import enumerate_n7 as E
import gram

MANDATED = [(8, 8, 5), (9, 9, 3), (10, 10, 1), (8, 13), (9, 12), (10, 11), (7, 14)]
SHARP = [(20, 1), (19, 2), (18, 3), (17, 4), (16, 5), (15, 6), (14, 7),
         (12, 8, 1), (11, 9, 1), (11, 8, 2), (10, 10, 1), (10, 9, 2), (10, 8, 3),
         (9, 9, 3), (9, 8, 4), (8, 8, 5)]
K2 = [(20, 1), (19, 2), (18, 3), (17, 4), (16, 5), (15, 6), (14, 7),
      (8, 13), (9, 12), (10, 11)]
K3 = [(8, 8, 5), (9, 8, 4), (9, 9, 3), (10, 8, 3), (10, 9, 2),
      (10, 10, 1), (11, 9, 1), (11, 8, 2), (12, 8, 1)]


def run_profile(profile, cap=None):
    k = len(profile)

    def prune(colour, v):
        if k == 2:
            if v < 3 or v >= 6:
                return False
        else:
            if v < 4 or v >= 6:
                return False
        if v == 5:
            return gram.prune_fast(colour, v + 1, k)
        st, _ = gram.decide(colour, v + 1, k)
        return st == "infeasible"

    t = time.time()
    st = E.search_orbit(profile, extra_prune=prune, collect=True, cap=cap)
    dt = time.time() - t
    survivors = st["survivors"]
    tally = {"infeasible": 0, "feasible": 0, "unknown": 0}
    open_cases = []
    for key in sorted(survivors):
        colour = dict(zip(E.EDGES, key))
        stt, info = gram.decide(colour, E.N, k)
        tally[stt] += 1
        if stt != "infeasible":
            open_cases.append((key, stt, info))
    return {"profile": profile, "nodes": st["nodes"], "leaves": st["leaves"],
            "truncated": st["stopped"], "time": dt,
            "orbits": len(survivors), "tally": tally, "open": open_cases,
            "levels": st["levels"]}


def fmt(r):
    t = r["tally"]
    return (f"profile={r['profile']!s:18s} orbits={r['orbits']:>6d} "
            f"infeasible={t['infeasible']:>6d} feasible={t['feasible']:>3d} "
            f"unknown={t['unknown']:>3d} nodes={r['nodes']:>8d} "
            f"levels={r['levels']} {'TRUNC' if r['truncated'] else ''} {r['time']:.1f}s")


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    cap = int(sys.argv[2]) if len(sys.argv) > 2 else None
    if which == "k2":
        profiles = K2
    elif which == "k3":
        profiles = K3
    else:
        profiles = SHARP + [p for p in MANDATED if p not in SHARP]
    for p in profiles:
        r = run_profile(p, cap=cap)
        print(fmt(r))
        for c, stt, info in r["open"]:
            print("    OPEN", stt, c, info)
        sys.stdout.flush()
