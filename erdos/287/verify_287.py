#!/usr/bin/env python3
"""Independent cross-checks for search287.c (Erdos #287).

Subcommands
-----------
all N        brute force every subset of {2..N} for N <= 12 (exact
             fractions), and the exact recursive enumeration for larger N;
             prints the solutions found, sorted.
dense A      brute force every 2-syndetic set (gaps in {1,2}) starting at
             a <= A with max <= cap(a) (cap checked exactly), no pruning;
             prints exact solutions and the minimal positive remainder
             (best near miss from below 1) per start.

Every reported "solution" is re-checked exactly with fractions.Fraction.
"""
import sys
from fractions import Fraction
from itertools import combinations


def all_bruteforce(N):
    sols = []
    for k in range(1, N):
        for c in combinations(range(2, N + 1), k):
            if sum(Fraction(1, x) for x in c) == 1:
                sols.append(c)
    return sorted(sols)


def all_recursive(N):
    # exact recursive enumeration, suffix-sum prune with Fractions
    suf = [Fraction(0)] * (N + 2)
    for d in range(N, 1, -1):
        suf[d] = suf[d + 1] + Fraction(1, d)
    sols = []

    def rec(rem, last, cur):
        if rem == 0:
            sols.append(tuple(cur))
            return
        d0 = max(last + 1, -(-rem.denominator // rem.numerator))
        for d in range(d0, N + 1):
            u = Fraction(1, d)
            if u > rem:
                break
            rest = rem - u
            if rest != 0 and rest > suf[d + 1]:
                continue
            rec(rest, d, cur + [d])

    rec(Fraction(1), 1, [])
    return sorted(sols)


def cap_of(a):
    """largest admissible maximum for a 2-syndetic set starting at a.
    Any such set with max M >= a+2T+1 has sum >= sum_{t<=T} 1/(a+2t+1) > 1
    once that pair sum exceeds 1, so M <= a+2T with T minimal such that
    the pair sum exceeds 1."""
    s = Fraction(0)
    t = 0
    while s <= 1:
        s += Fraction(1, a + 2 * t + 1)
        t += 1
    return a + 2 * (t - 1)


def dense_bruteforce(a):
    cap = cap_of(a)
    best = None      # smallest positive remainder seen at a leaf
    best_set = None
    sols = []

    def rec(cur, s):
        nonlocal best, best_set
        m = cur[-1]
        extended = False
        for nxt in (m + 1, m + 2):
            if nxt > cap:
                continue
            s2 = s + Fraction(1, nxt)
            if s2 > 1:
                continue
            extended = True
            cur.append(nxt)
            if s2 == 1:
                sols.append(tuple(cur))
            rec(cur, s2)
            cur.pop()
        if not extended:
            r = 1 - s
            if r > 0 and (best is None or r < best):
                best = r
                best_set = tuple(cur)

    rec([a], Fraction(1, a))
    return cap, sols, best, best_set


def main():
    cmd = sys.argv[1]
    if cmd == "all":
        N = int(sys.argv[2])
        sols = all_bruteforce(N) if N <= 12 else all_recursive(N)
        for s in sols:
            assert s[0] > 1 and len(set(s)) == len(s)
            assert sum(Fraction(1, x) for x in s) == 1
        print(f"N={N} solutions={len(sols)}")
        for s in sols:
            gaps = [b - a for a, b in zip(s, s[1:])]
            print(" ".join(map(str, s)), "maxgap=", max(gaps))
    elif cmd == "dense":
        A = int(sys.argv[2])
        for a in range(2, A + 1):
            cap, sols, best, best_set = dense_bruteforce(a)
            for s in sols:
                assert sum(Fraction(1, x) for x in s) == 1
            print(f"a={a} cap={cap} solutions={len(sols)} "
                  f"min_remainder={best} set={best_set}")
    else:
        raise SystemExit("usage: verify_287.py all N | dense A")


if __name__ == "__main__":
    main()
