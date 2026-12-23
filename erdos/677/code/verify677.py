#!/usr/bin/env python3
"""Independent exact verifier for the Erdos #677 evidence package.

This program shares no code and no algorithm with scan677.cpp:
  * LCM values are computed as exact Python integers with math.lcm over the
    literal block of consecutive integers;
  * exponent vectors are recomputed by trial division;
  * the fingerprint is reimplemented from its written specification.

Subcommands
  samek --cert-dir DIR --kmin A --kmax B --N N --Npy P
      Recompute every M(n,k) exactly for n <= P (a complete, hash-free
      census), compare it with the C++ certificate restricted to n <= P,
      and re-verify every full-range CLASS line exactly (all members equal,
      exponent vector matches, no disjoint pair).

  cross --cert FILE --Npy P
      Recompute the complete cross-length census for n,m <= P exactly and
      compare its disjoint solutions with the C++ certificate; re-verify
      every full-range XCLASS exactly.

  probe --file FILE
      Verify PROBE lines (n, k, fingerprint, vector) against an independent
      Python computation.

Exit status 0 iff every check passed.
"""

import argparse
import math
import sys
from collections import defaultdict

MASK64 = (1 << 64) - 1
GOLDEN = 0x9E3779B97F4A7C15
C1 = 0xBF58476D1CE4E5B9
C2 = 0x94D049BB133111EB

# ---------------------------------------------------------------- utilities


def lcm_block(n, k):
    """Exact M(n,k) as a Python integer."""
    return math.lcm(*range(n + 1, n + k + 1))


def splitmix64(z):
    z = (z + GOLDEN) & MASK64
    z = ((z ^ (z >> 30)) * C1) & MASK64
    z = ((z ^ (z >> 27)) * C2) & MASK64
    return (z ^ (z >> 31)) & MASK64


def fingerprint_from_vector(pairs):
    hx = 0
    hs = 0
    for p, e in pairs:
        v = splitmix64((p << 8) | e)
        hx ^= v
        hs = (hs + v) & MASK64
    return (hx ^ ((hs * GOLDEN) & MASK64)) & MASK64


def factor(x):
    """Trial-division factorisation; yields (prime, exponent) ascending."""
    out = []
    p = 2
    while p * p <= x:
        if x % p == 0:
            e = 0
            while x % p == 0:
                x //= p
                e += 1
            out.append((p, e))
        p = 3 if p == 2 else p + 2
    if x > 1:
        out.append((x, 1))
    return out


def vector_of_block(n, k):
    best = {}
    for x in range(n + 1, n + k + 1):
        for p, e in factor(x):
            if e > best.get(p, 0):
                best[p] = e
    return sorted(best.items())


def vec_str(pairs):
    if not pairs:
        return "1"
    parts = []
    for p, e in pairs:
        parts.append(str(p) if e == 1 else "%d^%d" % (p, e))
    return "*".join(parts)


def lcm_of_pairs(pairs):
    v = 1
    for p, e in pairs:
        v *= p**e
    return v


# --------------------------------------------------------------- cert parsing


def parse_kv(line):
    d = {}
    for tok in line.split()[1:]:
        key, _, val = tok.partition("=")
        d[key] = val
    return d


def parse_samek(path):
    summary, classes = {}, []
    with open(path) as fh:
        for line in fh:
            if line.startswith("CLASS"):
                d = parse_kv(line)
                classes.append(
                    {
                        "k": int(d["k"]),
                        "ns": [int(x) for x in d["ns"].split(",")],
                        "vec": d["vec"],
                        "maxdist": int(d["maxdist"]),
                        "disjoint": int(d["disjoint"]),
                    }
                )
            elif line.startswith("SUMMARY"):
                summary = parse_kv(line)
    return summary, classes


def parse_cross(path):
    summary, classes = {}, []
    cur = None
    with open(path) as fh:
        for line in fh:
            if line.startswith("XCLASS"):
                if cur:
                    classes.append(cur)
                d = parse_kv(line)
                cur = {"meta": d, "members": [], "vec": ""}
            elif line.strip().startswith("M ") and cur is not None:
                _, n, k = line.split()
                cur["members"].append((int(n), int(k)))
            elif line.strip().startswith("VEC") and cur is not None:
                cur["vec"] = line.split(maxsplit=1)[1].strip()
            elif line.startswith("SUMMARY"):
                summary = parse_kv(line)
    if cur:
        classes.append(cur)
    return summary, classes


# --------------------------------------------------------------- samek check


def check_samek(args):
    ok = True
    failures = []

    def bad(msg):
        nonlocal ok
        ok = False
        failures.append(msg)

    # Known overlapping collisions established by prior work.  They are used
    # only as a positive control that the pipeline really sees collisions.
    known = {
        5: [frozenset((0, 1)), frozenset((4, 5)), frozenset((9, 10)), frozenset((14, 15))],
        6: [frozenset((3, 4)), frozenset((5, 6)), frozenset((13, 15))],
    }

    for k in range(args.kmin, args.kmax + 1):
        path = "%s/samek_k%02d_N%d.txt" % (args.cert_dir, k, args.N)
        summary, classes = parse_samek(path)

        # ---- structure of the C++ certificate itself
        if int(summary["disjoint_pairs"]) != 0:
            bad("k=%d: certificate reports disjoint pairs" % k)
        for c in classes:
            if len(c["ns"]) < 2:
                bad("k=%d: class with <2 members" % k)
            for i in range(len(c["ns"])):
                for j in range(i + 1, len(c["ns"])):
                    if c["ns"][j] - c["ns"][i] >= k:
                        bad("k=%d: disjoint pair %d,%d" % (k, c["ns"][i], c["ns"][j]))
            if max(c["ns"][j] - c["ns"][i]
                   for i in range(len(c["ns"]))
                   for j in range(i + 1, len(c["ns"]))) != c["maxdist"]:
                bad("k=%d: maxdist mismatch in %s" % (k, c["ns"]))

        # ---- every full-range class re-verified exactly
        for c in classes:
            vals = {lcm_block(n, k) for n in c["ns"]}
            if len(vals) != 1:
                bad("k=%d: class %s is not exactly equal" % (k, c["ns"]))
                continue
            v = vector_of_block(c["ns"][0], k)
            if lcm_of_pairs(v) != vals.pop():
                bad("k=%d: vector does not form the value at %s" % (k, c["ns"]))
            if vec_str(v) != c["vec"]:
                bad("k=%d: vector string mismatch at %s" % (k, c["ns"]))

        # ---- complete hash-free census for n <= Npy
        vals = defaultdict(list)
        for n in range(0, args.Npy + 1):
            vals[lcm_block(n, k)].append(n)
        py = {frozenset(v) for v in vals.values() if len(v) > 1}
        cpp = set()
        for c in classes:
            r = frozenset(n for n in c["ns"] if n <= args.Npy)
            if len(r) > 1:
                cpp.add(r)
        if py != cpp:
            bad("k=%d: subrange census mismatch: py-only=%s cpp-only=%s"
                % (k, sorted(map(sorted, py - cpp))[:5],
                   sorted(map(sorted, cpp - py))[:5]))
        if k in known:
            missing = [g for g in known[k] if g not in cpp]
            if missing:
                bad("k=%d: known control collisions missing: %s" % (k, missing))

        # ---- summary arithmetic
        pairs = sum(len(c["ns"]) * (len(c["ns"]) - 1) // 2 for c in classes)
        maxd = max((c["maxdist"] for c in classes), default=0)
        if int(summary["equal_classes"]) != len(classes):
            bad("k=%d: equal_classes mismatch" % k)
        if int(summary["equal_pairs"]) != pairs:
            bad("k=%d: equal_pairs mismatch" % k)
        if int(summary["max_distance"]) != maxd:
            bad("k=%d: max_distance mismatch" % k)
        if int(summary["entries"]) != args.N + 1:
            bad("k=%d: entries mismatch" % k)

        print("samek k=%2d N=%d classes=%d pairs=%d maxdist=%d subrange[0,%d] OK"
              % (k, args.N, len(classes), pairs, maxd, args.Npy))

    for f in failures:
        print("FAIL:", f)
    print("samek:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


# ---------------------------------------------------------------- cross check


def check_cross(args):
    ok = True
    failures = []

    def bad(msg):
        nonlocal ok
        ok = False
        failures.append(msg)

    summary, classes = parse_cross(args.cert)

    # Known disjoint solutions from prior work (Erdos's examples, the forum
    # example M(8,4)=M(43,2), and Kawane's l=2 lists) as (n,k,m,l).
    known = {
        (4, 3, 13, 2),
        (3, 4, 19, 2),
        (8, 4, 43, 2),
        (153, 3, 1363, 2),
        (0, 7, 19, 2),
        (1, 6, 19, 2),
        (2, 5, 19, 2),
    }

    # ---- every full-range class re-verified exactly
    for c in classes:
        vals = {lcm_block(n, k) for n, k in c["members"]}
        if len(vals) != 1:
            bad("cross class not exactly equal: %s" % (c["members"],))
            continue
        v = vector_of_block(*c["members"][0])
        if lcm_of_pairs(v) != vals.pop():
            bad("cross vector does not form value: %s" % (c["members"],))
        if vec_str(v) != c["vec"]:
            bad("cross vector string mismatch: %s" % (c["members"],))

    # ---- collect certificate disjoint solutions
    cpp = set()
    for c in classes:
        ms = sorted(c["members"])
        for i in range(len(ms)):
            for j in range(i + 1, len(ms)):
                n, k = ms[i]
                m, l = ms[j]
                if m >= n + k:
                    cpp.add((n, k, m, l))

    # ---- complete independent census for n,m <= Npy
    vals = defaultdict(list)
    for k in range(2, args.K + 1):
        for n in range(0, args.Npy + 1):
            vals[lcm_block(n, k)].append((n, k))
    py = set()
    for members in vals.values():
        if len(members) < 2:
            continue
        for i in range(len(members)):
            for j in range(i + 1, len(members)):
                n, k = members[i]
                m, l = members[j]
                if n > m:
                    n, k, m, l = m, l, n, k
                if m >= n + k:
                    py.add((n, k, m, l))

    cpp_sub = {p for p in cpp if p[2] <= args.Npy}
    if py != cpp_sub:
        bad("cross subrange mismatch: py-only=%s cpp-only=%s"
            % (sorted(py - cpp_sub)[:5], sorted(cpp_sub - py)[:5]))
    missing = [p for p in known if p not in cpp]
    if missing:
        bad("known cross controls missing: %s" % missing)

    # summary arithmetic
    if int(summary["disjoint_pairs"]) != len(cpp):
        bad("cross disjoint_pairs mismatch")
    if int(summary["disjoint_l_ge_k"]) != sum(1 for p in cpp if p[3] >= p[1]):
        bad("cross disjoint_l_ge_k mismatch")

    print("cross N=%d K=%d classes=%d disjoint=%d subrange[0,%d] OK"
          % (args.N, args.K, len(classes), len(cpp), args.Npy))
    for f in failures:
        print("FAIL:", f)
    print("cross:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


# ---------------------------------------------------------------- probe check


def check_probe(args):
    ok = True
    checked = 0
    with open(args.file) as fh:
        for line in fh:
            if not line.startswith("PROBE"):
                continue
            d = parse_kv(line)
            n, k = int(d["n"]), int(d["k"])
            h = int(d["h"], 16)
            v = vector_of_block(n, k)
            if fingerprint_from_vector(v) != h:
                print("FAIL probe fingerprint n=%d k=%d: got %016x want %016x"
                      % (n, k, fingerprint_from_vector(v), h))
                ok = False
            if vec_str(v) != d["vec"]:
                print("FAIL probe vector n=%d k=%d: got %s want %s"
                      % (n, k, vec_str(v), d["vec"]))
                ok = False
            # the value itself must equal lcm of the block
            if lcm_of_pairs(v) != lcm_block(n, k):
                print("FAIL probe value n=%d k=%d" % (n, k))
                ok = False
            checked += 1
    if checked == 0:
        print("FAIL: no probes read")
        ok = False
    print("probe: %d probes %s" % (checked, "PASS" if ok else "FAIL"))
    return 0 if ok else 1


# ----------------------------------------------------------------------- main


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    a = sub.add_parser("samek")
    a.add_argument("--cert-dir", required=True)
    a.add_argument("--kmin", type=int, required=True)
    a.add_argument("--kmax", type=int, required=True)
    a.add_argument("--N", type=int, required=True)
    a.add_argument("--Npy", type=int, required=True)

    b = sub.add_parser("cross")
    b.add_argument("--cert", required=True)
    b.add_argument("--Npy", type=int, required=True)
    b.add_argument("--K", type=int, default=12)
    b.add_argument("--N", type=int, default=10000000)

    c = sub.add_parser("probe")
    c.add_argument("--file", required=True)

    args = ap.parse_args()
    if args.cmd == "samek":
        return check_samek(args)
    if args.cmd == "cross":
        return check_cross(args)
    return check_probe(args)


if __name__ == "__main__":
    sys.exit(main())
