"""Exact search for H2 counterexamples at n = 6, 7 with k = 2 or 3 classes.

H2 counterexample: an n-point set whose second largest distance class has
more than n pairs.  With k ordered classes (label 0 = smallest distance)
this is p[k-2] >= n+1.

The enumeration is the n7 pipeline (enumerate_n7.py, exact triangle cone
by Fourier-Motzkin) with the exact Gram test (gram.py: 3x3 principal minors
via Groebner bases, PSD on the cone).  The one-rare-class prune is DISABLED
(a counterexample to H2 need not have one rare class).
"""
import sys
import time
import multiprocessing as mp
import gram


def profiles(n, k):
    total = n * (n - 1) // 2
    out = []

    def rec(i, rem, cur):
        if i == k - 1:
            if 1 <= rem <= total:
                cur = cur + [rem]
                if cur[k - 2] >= n + 1:
                    out.append(tuple(cur))
            return
        for x in range(1, rem - (k - 1 - i) + 1):
            rec(i + 1, rem - x, cur + [x])

    rec(0, total, [])
    return out


def worker(args):
    n, profile, cap = args
    if n == 6:
        import enumerate_6 as E
    else:
        import enumerate_n7 as E
    k = len(profile)

    def prune(colour, v):
        if k == 2:
            if v < 3 or v >= n - 1:
                return False
        else:
            if v < 4 or v >= n - 1:
                return False
        if v == n - 2:
            return gram.prune_fast(colour, v + 1, k)
        st, _ = gram.decide(colour, v + 1, k)
        return st == "infeasible"

    t = time.time()
    st = E.search_orbit(profile, extra_prune=prune, collect=True, cap=cap)
    dt = time.time() - t
    tally = {"infeasible": 0, "feasible": 0, "unknown": 0}
    open_cases = []
    for key in sorted(st["survivors"]):
        colour = dict(zip(E.EDGES, key))
        stt, info = gram.decide(colour, E.N, k)
        tally[stt] += 1
        if stt != "infeasible":
            open_cases.append((key, stt, repr(info)[:200]))
    return {"n": n, "profile": profile, "nodes": st["nodes"],
            "orbits": len(st["survivors"]), "tally": tally,
            "open": open_cases, "time": dt, "trunc": st["stopped"]}


def fmt(r):
    t = r["tally"]
    s = ("n=%d profile=%-12s orbits=%6d infeasible=%6d feasible=%3d unknown=%3d "
         "nodes=%8d %s %.1fs"
         % (r["n"], r["profile"], r["orbits"], t["infeasible"], t["feasible"],
            t["unknown"], r["nodes"], "TRUNC" if r["trunc"] else "", r["time"]))
    if r["open"]:
        s += "  OPEN=%d" % len(r["open"])
    return s


if __name__ == "__main__":
    n = int(sys.argv[1])
    ks = [int(a) for a in sys.argv[2].split(",")]
    cap = int(sys.argv[3]) if len(sys.argv) > 3 else None
    ps = []
    for k in ks:
        ps += profiles(n, k)
    print("n=%d profiles=%d" % (n, len(ps)))
    sys.stdout.flush()
    with mp.Pool(min(16, len(ps))) as pool:
        for r in pool.imap(worker, [(n, p, cap) for p in ps]):
            print(fmt(r))
            for c, stt, info in r["open"]:
                print("    OPEN", stt, c, info)
            sys.stdout.flush()
