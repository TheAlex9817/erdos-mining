#!/usr/bin/env python3
"""verify982.py -- independent verifier for the Erdos #982 lattice search.

The C++ enumerator (code/enum_convex.cpp) prunes with a monotone-chain hull.
This verifier is deliberately independent:

  * convex position is decided by a different algorithm: exact angular order
    around the centroid (integer predicates, no floating point), then all
    consecutive turns must be strictly positive;
  * M(P) is recomputed from the coordinates with Python integers;
  * in `exhaustive` mode the whole grid is re-enumerated with
    itertools.combinations and every aggregate in the C++ header is compared.

Modes
  file        F            verify every MIN/EQ polygon stored in certificate F
  exhaustive  --L L --n n F   independent full enumeration of the same box,
                             compared against the C++ aggregate in F
  controls                 built-in controls (known values, rejections, the
                           cyclic-polygon bound); exit 1 on any failure

Exit codes: 0 OK, 1 FAIL, 2 usage.
"""
import argparse
import itertools
import sys
from functools import cmp_to_key


def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def in_convex_position(pts):
    """True iff all points are strict vertices of their convex hull.

    Exact: order the points by angle around the centroid; the set is in
    convex position iff no two points lie on the same ray from the centroid
    and every consecutive turn is strictly left.
    """
    k = len(pts)
    if k < 3:
        return False
    sx = sum(p[0] for p in pts)
    sy = sum(p[1] for p in pts)
    vec = [(p[0] * k - sx, p[1] * k - sy) for p in pts]
    if any(v == (0, 0) for v in vec):
        return False

    def half(v):
        return 0 if (v[1] > 0 or (v[1] == 0 and v[0] > 0)) else 1

    def cmp(i, j):
        hi, hj = half(vec[i]), half(vec[j])
        if hi != hj:
            return -1 if hi < hj else 1
        c = vec[i][0] * vec[j][1] - vec[i][1] * vec[j][0]
        return -1 if c > 0 else (1 if c < 0 else 0)

    order = sorted(range(k), key=cmp_to_key(cmp))
    for t in range(k):
        i, j = order[t], order[(t + 1) % k]
        if vec[i][0] * vec[j][1] - vec[i][1] * vec[j][0] == 0:
            return False  # same ray from the centroid
    for t in range(k):
        a, b, c = pts[order[t]], pts[order[(t + 1) % k]], pts[order[(t + 2) % k]]
        if cross(a, b, c) <= 0:
            return False
    return True


def distinct_counts(pts):
    """Number of distinct squared distances from each vertex."""
    out = []
    for i in range(len(pts)):
        ds = {(pts[j][0] - pts[i][0]) ** 2 + (pts[j][1] - pts[i][1]) ** 2
              for j in range(len(pts)) if j != i}
        out.append(len(ds))
    return out


def M_of(pts):
    if not in_convex_position(pts):
        raise ValueError("not in convex position")
    return max(distinct_counts(pts))


def parse_cert(path):
    L = n = None
    header = {}
    stored = []
    with open(path) as f:
        for line in f:
            line = line.rstrip("\n")
            if line.startswith("# enum_convex"):
                fields = dict(tok.split("=") for tok in line.split() if "=" in tok)
                L = int(fields["L"])
                n = int(fields["n"])
            elif line.startswith("MIN ") or line.startswith("EQ "):
                tok = line.split()
                typ = tok[0]
                M = int(tok[1].split("=")[1])
                idx = [int(t) for t in tok[2:]]
                stored.append((typ, M, idx))
            elif line and not line.startswith("#") and " " in line:
                k, v = line.split(None, 1)
                header[k] = v.strip()
    if L is None or n is None:
        raise SystemExit("FAIL: %s has no enum_convex header" % path)
    return L, n, header, stored


def coords(idx, L):
    return [(i % (L + 1), i // (L + 1)) for i in idx]


def verify_file(path):
    L, n, header, stored = parse_cert(path)
    if "min_M" not in header:
        raise SystemExit("FAIL: %s has no min_M (empty run?)" % path)
    minM = int(header["min_M"])
    numMin = int(header["num_minimizers"])
    numEq = int(header["equality_cases_M_le_floor_half"])
    seen = set()
    nmin = neq = 0
    for typ, M, idx in stored:
        pts = coords(idx, L)
        if len(set(pts)) != n or len(pts) != n:
            raise SystemExit("FAIL: %s: %s line is not an %d-set" % (path, typ, n))
        key = (typ, tuple(sorted(idx)))
        if key in seen:
            raise SystemExit("FAIL: %s: duplicate stored polygon" % path)
        seen.add(key)
        if not in_convex_position(pts):
            raise SystemExit("FAIL: %s: stored polygon is not convex: %s" % (path, idx))
        Mre = M_of(pts)
        if Mre != M:
            raise SystemExit("FAIL: %s: stored M=%d but recomputed M=%d" % (path, M, Mre))
        if typ == "MIN":
            nmin += 1
            if M != minM:
                raise SystemExit("FAIL: %s: MIN line M=%d != min_M=%d" % (path, M, minM))
        else:
            neq += 1
            if M > n // 2:
                raise SystemExit("FAIL: %s: EQ line with M=%d > floor(n/2)=%d" % (path, M, n // 2))
    if nmin != min(numMin, 64):
        raise SystemExit("FAIL: %s: %d stored MIN lines but num_minimizers=%d" % (path, nmin, numMin))
    if neq != min(numEq, 64):
        raise SystemExit("FAIL: %s: %d stored EQ lines but equality_cases=%d" % (path, neq, numEq))
    print("OK file %s: L=%d n=%d count=%s min_M=%d minimizers=%d equality=%d (%d stored lines checked)"
          % (path, L, n, header.get("count_convex", "?"), minM, numMin, numEq, len(stored)))
    return True


def exhaustive_crosscheck(path):
    """Re-enumerate the box independently and compare every aggregate."""
    L, n, header, _ = parse_cert(path)
    pts_all = [(x, y) for y in range(L + 1) for x in range(L + 1)]
    count = 0
    hist = {}
    for comb in itertools.combinations(pts_all, n):
        if not in_convex_position(comb):
            continue
        count += 1
        M = max(distinct_counts(comb))
        hist[M] = hist.get(M, 0) + 1
    minM = min(hist) if hist else None
    cmin = int(header["min_M"])
    ccount = int(header["count_convex"])
    cnum = int(header["num_minimizers"])
    ceq = int(header["equality_cases_M_le_floor_half"])
    ok = True
    if count != ccount:
        print("FAIL: count %d != C++ %d" % (count, ccount)); ok = False
    if minM != cmin:
        print("FAIL: min_M %s != C++ %d" % (minM, cmin)); ok = False
    if hist.get(minM, 0) != cnum:
        print("FAIL: minimizers %d != C++ %d" % (hist.get(minM, 0), cnum)); ok = False
    eq = sum(v for m, v in hist.items() if m <= n // 2)
    if eq != ceq:
        print("FAIL: equality cases %d != C++ %d" % (eq, ceq)); ok = False
    # full histogram comparison
    chist = {}
    for tok in header.get("hist", "").split():
        m, v = tok.split(":")
        chist[int(m[2:])] = int(v)
    if chist != hist:
        print("FAIL: histogram %s != C++ %s" % (dict(sorted(hist.items())), dict(sorted(chist.items())))); ok = False
    if ok:
        print("OK exhaustive L=%d n=%d: count=%d min_M=%d hist=%s (independent Python enumeration)"
              % (L, n, count, minM, dict(sorted(hist.items()))))
        return True
    return False


def controls():
    ok = True

    def expect(name, pts, wantM):
        nonlocal ok
        try:
            got = M_of(pts)
        except ValueError:
            got = "rejected"
        status = "OK" if got == wantM else "FAIL"
        if status == "FAIL":
            ok = False
        print("%s control %-28s M=%-8s expected %s" % (status, name, got, wantM))

    def expect_reject(name, pts):
        nonlocal ok
        good = not in_convex_position(pts)
        if not good:
            ok = False
        print("%s control %-28s rejected=%s" % ("OK" if good else "FAIL", name, good))

    expect("square", [(0, 0), (1, 0), (1, 1), (0, 1)], 2)
    expect("rhombus 3-4-5", [(0, 0), (3, 4), (8, 4), (5, 0)], 2)
    expect("rectangle 2x1", [(0, 0), (2, 0), (2, 1), (0, 1)], 3)
    expect("integer hexagon", [(0, 0), (2, 0), (3, 1), (2, 2), (0, 2), (-1, 1)], 4)
    expect_reject("square + centre", [(0, 0), (2, 0), (2, 2), (0, 2), (1, 1)])
    expect_reject("square + edge midpoint", [(0, 0), (2, 0), (2, 2), (0, 2), (1, 0)])
    expect_reject("three collinear", [(0, 0), (1, 0), (2, 0), (1, 1), (0, 1), (1, 2)])
    expect_reject("duplicate point", [(0, 0), (1, 0), (1, 1), (0, 1), (1, 0)])

    # Solved variant (Formal Conjectures 982.variants.concyclic): for points on
    # a common circle every vertex has >= floor(n/2) distinct distances.
    circle = [(5, 0), (4, 3), (3, 4), (0, 5), (-3, 4), (-4, 3), (-5, 0), (-4, -3)]
    n = len(circle)
    rs = distinct_counts(circle)
    cyc = in_convex_position(circle) and all(r >= n // 2 for r in rs)
    if not cyc:
        ok = False
    print("%s control %-28s R(v)=%s floor(n/2)=%d" %
          ("OK" if cyc else "FAIL", "cyclic octagon on x^2+y^2=25", rs, n // 2))
    print("CONTROLS " + ("OK" if ok else "FAILED"))
    return ok


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="mode", required=True)
    p = sub.add_parser("file")
    p.add_argument("path")
    p = sub.add_parser("exhaustive")
    p.add_argument("path")
    sub.add_parser("controls")
    args = ap.parse_args()
    if args.mode == "file":
        verify_file(args.path)
    elif args.mode == "exhaustive":
        if not exhaustive_crosscheck(args.path):
            sys.exit(1)
    else:
        if not controls():
            sys.exit(1)


if __name__ == "__main__":
    main()
