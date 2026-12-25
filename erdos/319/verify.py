#!/usr/bin/env python3
"""Independent exact verifier for the Erdős #319 lower-bound package.

Checks every row of results/table.tsv:
  * a cited explicit witness file with distinct denominators in {1..N},
    signs in {-1,+1}, exact zero signed reciprocal sum;
  * exact minimality: exactly two subsets (empty and full) have signed sum 0,
    counted exhaustively by a pruned exact integer subset-sum DP;
  * the witness size is at least the row's certified_lower_bound.
Also runs one positive and several negative controls.
Exit code 0 iff everything passes.
"""
import json
import os
import sys
from collections import Counter
from fractions import Fraction
from math import gcd, lcm

BASE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(BASE, "results")


def largest_prime_factor(n):
    p = 1
    d = 2
    while n > 1:
        while n % d == 0:
            p = d
            n //= d
        d += 1 if d == 2 else 2
        if d * d > n and n > 1:
            p = max(p, n)
            break
    return p


def count_zero_subsets(terms):
    """Exact number of subsets of terms whose signed reciprocal sum is zero.

    Scale by L = lcm(n) to integers v_i = sign * L/n_i and count subsets
    summing to 0.  After each term, sums not divisible by the gcd of all
    remaining v_i are discarded: the remaining terms can only add a multiple
    of that gcd, so such sums can never reach 0.
    """
    ns = [n for n, _ in terms]
    signs = [s for _, s in terms]
    L = lcm(*ns)
    order = sorted(range(len(ns)), key=lambda i: (-largest_prime_factor(ns[i]), ns[i]))
    v = [signs[i] * (L // ns[i]) for i in order]
    c = Counter({0: 1})
    for idx, x in enumerate(v):
        d = Counter(c)
        for s, m in c.items():
            d[s + x] += m
        if idx + 1 < len(v):
            g = 0
            for y in v[idx + 1:]:
                g = gcd(g, abs(y))
            if g > 1:
                d = Counter({s: m for s, m in d.items() if s % g == 0})
        else:
            d = Counter({s: m for s, m in d.items() if s == 0})
        c = d
    return c.get(0, 0)


def check_witness(terms, N, lower_bound=None, expected_size=None):
    """Return (ok, msg). Exact arithmetic + exact exhaustive minimality."""
    if not isinstance(terms, list) or not terms:
        return False, "empty or malformed term list"
    ns = []
    for item in terms:
        if not isinstance(item, list) or len(item) != 2:
            return False, f"malformed term {item!r}"
        n, s = item
        if type(n) is not int or type(s) is not int:
            return False, f"non-integer term {item!r}"
        if not (1 <= n <= N):
            return False, f"denominator {n} outside 1..{N}"
        if s not in (-1, 1):
            return False, f"sign {s} not +/-1"
        ns.append(n)
    if len(set(ns)) != len(ns):
        return False, "duplicate denominators"
    if expected_size is not None and len(terms) != expected_size:
        return False, f"size {len(terms)} != expected {expected_size}"
    if lower_bound is not None and len(terms) < lower_bound:
        return False, f"witness size {len(terms)} < certified lower bound {lower_bound}"
    rsum = sum((Fraction(s, n) for n, s in terms), Fraction(0, 1))
    if rsum != 0:
        return False, f"rational sum is {rsum}, not 0"
    L = lcm(*ns)
    intsum = sum(s * (L // n) for n, s in terms)
    if intsum != 0:
        return False, f"scaled integer sum is {intsum}, not 0"
    z = count_zero_subsets(terms)
    if z != 2:
        return False, f"zero-sum subset count {z} != 2 (not primitive)"
    return True, f"size={len(terms)} zero-sum-subsets={z} (empty and full only)"


def read_rows():
    path = os.path.join(RESULTS, "table.tsv")
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        header = f.readline().rstrip("\n").split("\t")
        for line in f:
            if line.strip():
                rows.append(dict(zip(header, line.rstrip("\n").split("\t"))))
    return rows


def controls():
    pos = [[1, 1], [2, -1], [3, -1], [6, -1]]
    ok, msg = check_witness(pos, 6, 4)
    if not ok:
        raise AssertionError(f"positive control failed: {msg}")
    print(f"POSITIVE CONTROL ACCEPTED: [1,2,3,6] -> {msg}")
    bad_controls = [
        ("wrong sign", [[1, -1], [2, -1], [3, -1], [6, -1]], 6, None),
        ("nonprimitive union", [[1, 1], [2, -1], [3, -1], [6, -1],
                                [4, 1], [5, -1], [20, -1]], 20, None),
        ("duplicate denominator", [[1, 1], [1, -1], [2, -1], [2, 1]], 2, None),
        ("denominator above N", [[1, 1], [2, -1], [3, -1], [7, -1]], 6, None),
        ("bad sign", [[1, 2], [2, -1], [3, -1], [6, -1]], 6, None),
    ]
    for name, terms, N, exp in bad_controls:
        ok, msg = check_witness(terms, N, exp)
        if ok:
            raise AssertionError(f"negative control accepted: {name}")
        print(f"NEGATIVE CONTROL REJECTED: {name} -> {msg}")


def main():
    controls()
    rows = read_rows()
    if not rows:
        print("VIOLATION: empty table", file=sys.stderr)
        raise SystemExit(10)
    Ns = [int(r["N"]) for r in rows]
    if Ns != list(range(Ns[0], Ns[0] + len(Ns))):
        print(f"VIOLATION: N column is not contiguous: {Ns}", file=sys.stderr)
        raise SystemExit(10)
    for r in rows:
        N = int(r["N"])
        lb = int(r["certified_lower_bound"])
        wf = r["witness"]
        path = os.path.join(RESULTS, wf)
        obj = json.load(open(path, "r", encoding="utf-8"))
        terms = obj["terms"]
        ok, msg = check_witness(terms, N, lb)
        if not ok:
            print(f"VIOLATION: N={N}: {msg}", file=sys.stderr)
            raise SystemExit(10)
        print(f"VERIFIED LOWER BOUND N={N} >= {lb} witness={wf}: {msg}")
    print(f"VERDICT: ALL_CHECKS_PASSED ({len(rows)} lower-bound rows, N={Ns[0]}..{Ns[-1]})")


if __name__ == "__main__":
    main()
