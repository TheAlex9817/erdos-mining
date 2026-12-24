#!/usr/bin/env python3
"""Independent verification of the A388302 / Erdos #393 computational results.

Checks, using Python arbitrary-precision integers only (no C++ code reused):
  1. All 78 known OEIS b-file terms (n=2..79) are reproduced exactly.
  2. For every n=2..500, the recorded solution tuple consists of distinct
     positive integers with max-min = a(n) and product exactly n!.
  3. Continuity of the computed sequence for n=2..500 and a(n) <= n-2 (n>=3).
  4. Optional independent exhaustive re-check (--recheck N) for a given n:
     re-derives the completeness bound from scratch (integer nth roots of n!,
     divisors of n! in candidate windows, exact subset-product search) and
     confirms no factorization with span < a(n) exists.

Usage:
  python3 verify.py                     # checks 1-3 across all logs
  python3 verify.py --recheck 100        # also independent exhaustive check of n=100
"""
import argparse
import glob
import math
import os
import re
import sys
from functools import lru_cache

ROOT = os.path.dirname(os.path.abspath(__file__))
LOG_GLOB = os.path.join(ROOT, "logs", "exact_*.txt")
OEIS_BFILE = "/tmp/opencode/393/b388302.txt"
LINE = re.compile(
    r"^n=(\d+) a=(\d+) t=(\d+) divs=(\d+) cands=(\d+) divPass=(\d+) "
    r"dfsCalls=(\d+) nodes=(\d+) time=([0-9.e+-]+)s total=([0-9.e+-]+)s sol=\[(.*)\]$"
)


def load_logs():
    entries = {}
    for path in sorted(glob.glob(LOG_GLOB)):
        with open(path) as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                m = LINE.match(line)
                if not m:
                    raise ValueError("Unparsed log line in %s: %s" % (path, line))
                n = int(m.group(1))
                if n in entries:
                    raise ValueError("Duplicate n=%d" % n)
                entries[n] = {
                    "a": int(m.group(2)),
                    "t": int(m.group(3)),
                    "divs": int(m.group(4)),
                    "cands": int(m.group(5)),
                    "divPass": int(m.group(6)),
                    "dfsCalls": int(m.group(7)),
                    "nodes": int(m.group(8)),
                    "time": float(m.group(9)),
                    "total": float(m.group(10)),
                    "sol": [int(x) for x in m.group(11).split(",")],
                }
    return entries


def check_certificates(entries):
    for n, e in sorted(entries.items()):
        sol = e["sol"]
        assert len(sol) == e["t"], (n, "t mismatch")
        assert len(set(sol)) == len(sol), (n, "factors not distinct")
        assert all(x >= 1 for x in sol), (n, "non-positive factor")
        assert sol == sorted(sol), (n, "factors unsorted")
        assert sol[-1] - sol[0] == e["a"], (n, "span mismatch")
        assert e["a"] >= 1, (n, "span < 1")
        prod = math.prod(sol)
        fact = math.factorial(n)
        assert prod == fact, (n, "product != n!")
        if n >= 3:
            assert sol[0] >= 2, (n, "a_1 = 1 (non-minimal)")
        if n >= 3:
            assert e["a"] <= n - 2, (n, "exceeds trivial bound n-2")
    print("OK: %d certificates verified exactly (distinctness, span, product = n!)" % len(entries))


def check_oeis(entries):
    known = {}
    if os.path.exists(OEIS_BFILE):
        with open(OEIS_BFILE) as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                n, v = map(int, line.split())
                known[n] = v
    else:
        # embedded copy of A388302 b-file (n=2..79)
        data = (
            "1, 1, 2, 2, 2, 2, 4, 6, 7, 6, 9, 9, 9, 12, 14, 12, 15, 16, 17, 18, "
            "19, 19, 20, 21, 22, 24, 24, 24, 27, 27, 29, 30, 30, 32, 34, 33, 34, "
            "34, 37, 37, 38, 38, 39, 41, 41, 41, 44, 45, 46, 46, 48, 48, 50, 50, "
            "52, 53, 53, 53, 56, 56, 56, 58, 62, 62, 64, 64, 64, 64, 66, 66, 68, "
            "68, 68, 70, 71, 72, 73, 72"
        )
        vals = [int(x.strip()) for x in data.split(",")]
        assert len(vals) == 78
        known = {n + 2: v for n, v in enumerate(vals)}
    assert len(known) == 78
    for n, v in known.items():
        assert n in entries and entries[n]["a"] == v, ("OEIS mismatch", n, v)
    print("OK: all 78 known OEIS A388302 terms (n=2..79) reproduced exactly")


def isqrt(x):
    return math.isqrt(x)


def ith_root_floor(x, k):
    """Exact floor(x^(1/k)) for positive integer x."""
    if k == 1:
        return x
    hi = 1 << ((x.bit_length() + k - 1) // k + 1)
    lo = 1
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if mid ** k <= x:
            lo = mid
        else:
            hi = mid - 1
    return lo


@lru_cache(maxsize=None)
def prime_exps(n):
    """Dict prime -> exponent in n!"""
    out = {}
    for p in range(2, n + 1):
        if all(p % q for q in range(2, isqrt(p) + 1)):
            e, q = 0, p
            while q <= n:
                e += n // q
                q *= p
            out[p] = e
    return out


def subset_sum_vec(vectors, target, exps_keys):
    """Exact DFS subset selection of vectors summing to target (list of ints)."""
    P = len(exps_keys)
    suf = [[0] * P for _ in range(len(vectors) + 1)]
    for i in range(len(vectors) - 1, -1, -1):
        for p in range(P):
            suf[i][p] = suf[i + 1][p] + vectors[i][p]
    tgt = list(target)

    def rec(i):
        if all(x == 0 for x in tgt):
            return []
        if i == len(vectors):
            return None
        if any(tgt[p] > suf[i][p] for p in range(P)):
            return None
        v = vectors[i]
        if all(v[p] <= tgt[p] for p in range(P)):
            for p in range(P):
                tgt[p] -= v[p]
            r = rec(i + 1)
            for p in range(P):
                tgt[p] += v[p]
            if r is not None:
                return [i] + r
        return rec(i + 1)

    return rec(0)


def recheck(n):
    """Independent exhaustive verification of a(n) from scratch (small/medium n)."""
    fact = math.factorial(n)
    exps = prime_exps(n)
    keys = sorted(exps)
    target = [exps[p] for p in keys]
    P = len(keys)

    def div_vec(d):
        v = []
        r = d
        for p in keys:
            e = 0
            while r % p == 0:
                r //= p
                e += 1
            v.append(e)
        assert r == 1
        return v

    # All candidate starts: divisors of n! in [b_t-(n-2), b_t] for t=2..n-1
    bs = set()
    for t in range(2, n):
        bs.add(ith_root_floor(fact, t))
    cand_lo = {b - (n - 2) for b in bs}
    relevant = []  # divisors of n! in union of [b-(n-2), b+(n-2)]
    for b in sorted(bs):
        for d in range(max(2, b - (n - 2)), b + (n - 2) + 1):
            if fact % d == 0:
                relevant.append(d)
    relevant = sorted(set(relevant))
    vecs = {d: div_vec(d) for d in relevant}
    starts = sorted(d for d in relevant if any(b - (n - 2) <= d <= b for b in bs))
    a_bound = None
    for x in starts:
        W = [d for d in relevant if x <= d <= x + (n - 2)]
        if x not in W:
            continue
        for m in range(1, n - 1):
            xm = x + m
            if xm not in W:
                continue
            if a_bound is not None and m >= a_bound:
                break
            sub = [d for d in W if x <= d <= xm]
            T = [sum(vecs[d][p] for d in sub) for p in range(P)]
            U = [T[p] - target[p] for p in range(P)]
            if any(u < 0 for u in U):
                continue
            inner = sub[1:-1]
            iv = [vecs[d] for d in inner]
            # unused subset of inner items must have exponent vector U
            r = subset_sum_vec(iv, U, keys)
            if r is not None:
                a_bound = m
                break
    return a_bound


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--recheck", type=int, default=None, help="independent exhaustive recheck of n")
    args = ap.parse_args()
    entries = load_logs()
    ns = sorted(entries)
    assert ns == list(range(2, max(ns) + 1)), "gap in computed range"
    check_certificates(entries)
    check_oeis(entries)
    print("OK: continuous range n=%d..%d (%d terms); new terms beyond 79: %d"
          % (ns[0], ns[-1], len(ns), len(ns) - 78))
    if args.recheck is not None:
        got = recheck(args.recheck)
        exp = entries[args.recheck]["a"]
        assert got == exp, ("independent recheck mismatch", args.recheck, got, exp)
        print("OK: independent exhaustive recheck n=%d -> a(%d)=%d" % (args.recheck, args.recheck, got))


if __name__ == "__main__":
    main()
