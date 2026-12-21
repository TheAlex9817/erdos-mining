#!/usr/bin/env python3
"""Erdos #132, n = 7: exact derivation of the multiplicity profiles that a
counterexample ("at most one rare distance") can have.

Definitions (erdosproblems #132, see erdos/132/REPORT.md):
  m_A(d) = number of unordered pairs of A at distance d,
  d is RARE  <=>  1 <= m_A(d) <= n.

For n = 7 a counterexample has EXACTLY ONE rare class (Hopf-Pannwitz: the
diameter is always rare).  If the set has k distinct distances with
multiplicities m_1..m_k, one of them r <= 7 and every other one >= 8, and
    C(7,2) = 21 = r + sum(m_i, i != rare) >= r + 8(k-1)
so 8(k-1) <= 21-r <= 20, hence k <= 3 (and k >= 2 because a single class
would have 21 > 7 pairs).

This script lists every partition of 21 with at most one part <= 7
(the closed condition, i.e. no use of Hopf-Pannwitz), and the subset that
has EXACTLY one part <= 7 with all others >= 8 (the sharp list).
"""
from itertools import combinations

N = 7
T = N * (N - 1) // 2


def partitions_with_at_most_one_small_part(total, max_parts, small_max):
    """All non-increasing partitions of `total` into 1..max_parts parts
    with at most one part <= small_max."""
    out = []

    def rec(remaining, max_part, parts):
        if remaining == 0:
            out.append(tuple(parts))
            return
        if len(parts) == max_parts:
            return
        for p in range(min(max_part, remaining), 0, -1):
            parts.append(p)
            rec(remaining - p, p, parts)
            parts.pop()

    rec(total, total, [])
    return [p for p in out if sum(1 for m in p if m <= small_max) <= 1]


def main():
    closed = partitions_with_at_most_one_small_part(T, 3, N)
    sharp = [p for p in closed
             if sum(1 for m in p if m <= N) == 1
             and all(m >= N + 1 for m in p if m > N)]
    print("n = 7, 21 pairs, rare <=> multiplicity <= 7")
    print()
    print("A. partitions of 21 with <= 3 parts and at most one part <= 7")
    print("   (a counterexample must have k <= 3; k = 1 is impossible):")
    for p in sorted(closed, reverse=True):
        print("   ", p)
    print()
    print("B. sharp list: exactly one part <= 7 and all others >= 8:")
    for p in sorted(sharp, reverse=True):
        print("   ", p)
    print()
    mandated = [(8, 8, 5), (9, 9, 3), (10, 10, 1), (8, 13), (9, 12), (10, 11), (7, 14)]
    print("C. profiles mandated by the task:")
    for p in mandated:
        p = tuple(sorted(p, reverse=True))
        status = []
        if sum(p) != T:
            status.append("sum != 21")
        nr = sum(1 for m in p if m <= N)
        status.append(f"{nr} rare class(es)")
        if p in sharp:
            status.append("in sharp list")
        else:
            status.append("NOT in sharp list")
        print("   ", p, "->", "; ".join(status))
    print()
    print("D. sharp profiles missing from the mandated list:")
    for p in sorted(sharp, reverse=True):
        if p not in {tuple(sorted(q, reverse=True)) for q in mandated}:
            print("   ", p)
    print()
    print("E. mandated profiles not in the sharp list:")
    for q in mandated:
        q = tuple(sorted(q, reverse=True))
        if q not in sharp:
            print("   ", q, f"({sum(1 for m in q if m <= N)} rare class(es))")


if __name__ == "__main__":
    main()
