#!/usr/bin/env python3
"""Window identity and saturation certificate (Erdos #132, general_growth).

Part A [PROVED, checked exactly here]: for every n, k, N with R = k - N and
s = k - floor(n/2),
    N <= max(s, 0)   <=>   R >= min(k, floor(n/2)),                       (W)
and for eps = p/q, C >= 0,
    N <= (1 - eps) s + C   =>   R >= floor(n/2) + eps s - C.
Part B [EXACT]: saturated profiles satisfy every pair-count identity yet have
N >> s, so no argument using only the pair count can prove W.

Run: python3 scripts/window.py
"""
from exactlib import classify


def check_equivalence(nmax=40, samples=200000, seed=132):
    """Exhaustive for n <= nmax, then deterministic pseudo-random spot checks."""
    count = 0
    for n in range(3, nmax + 1):
        for k in range(0, n * (n - 1) // 2 + 1):
            for N in range(0, k + 1):
                R = k - N
                s = k - n // 2
                assert (N <= max(s, 0)) == (R >= min(k, n // 2)), (n, k, N)
                count += 1
    x = seed
    for _ in range(samples):
        x = (1103515245 * x + 12345) % (1 << 31)
        n = 3 + x % 2000
        x = (1103515245 * x + 12345) % (1 << 31)
        k = x % (n * (n - 1) // 2 + 1)
        x = (1103515245 * x + 12345) % (1 << 31)
        N = x % (k + 1)
        R = k - N
        s = k - n // 2
        assert (N <= max(s, 0)) == (R >= min(k, n // 2)), (n, k, N)
        count += 1
    return count


def check_epsilon(nmax=40, eps=((1, 2), (1, 3)), Cmax=2):
    """N <= (1-eps)s + C  =>  R >= floor(n/2) + eps s - C, in integers.

    With eps = p/q the hypothesis is q*N <= (q-p)*s + q*C and the conclusion
    is q*R >= q*(n//2) + p*s - q*C.
    """
    count = 0
    for n in range(3, nmax + 1):
        for k in range(0, n * (n - 1) // 2 + 1):
            s = k - n // 2
            for N in range(0, k + 1):
                R = k - N
                for (p, q) in eps:
                    for C in range(0, Cmax + 1):
                        if q * N <= (q - p) * s + q * C:
                            assert q * R >= q * (n // 2) + p * s - q * C, (n, k, N, p, q, C)
                            count += 1
    return count


def classify_list(prof, n):
    """(k,R,N) for a list of multiplicities, one entry per distance class."""
    k = len(prof)
    R = sum(1 for m in prof if m <= n)
    return k, R, k - R


def saturated_odd(n):
    """(n+1,...,n+1, r1, r2), r1 + r2 = t + 2 for n = 2t+1: k = t+1, R = 2."""
    t = n // 2
    return [n + 1] * (t - 1) + [1, t + 1]


def saturated_even(n):
    """(n+1,...,n+1, n, 1, 1) for n = 2t: k = t+1, R = 3."""
    t = n // 2
    return [n + 1] * (t - 2) + [n, 1, 1]


def check_saturation(nmin=7, nmax=51):
    """Every saturated profile passes the pair count; N exceeds s."""
    rows = []
    for n in range(nmin, nmax + 1, 2):
        prof = saturated_odd(n)
        k, R, N = classify_list(prof, n)
        assert sum(prof) == n * (n - 1) // 2
        assert k == n // 2 + 1 and R == 2 and N == k - R
        assert 1 <= min(prof) and prof[-1] <= n   # a diameter class <= n is allowed
        rows.append((n, k, R, N, k - n // 2))
    for n in range(8, nmax + 1, 2):
        prof = saturated_even(n)
        k, R, N = classify_list(prof, n)
        assert sum(prof) == n * (n - 1) // 2
        assert k == n // 2 + 1 and R == 3
        rows.append((n, k, R, N, k - n // 2))
    return rows


def main():
    print("Part A: the window identity (exact)")
    c = check_equivalence()
    print("  N <= max(s,0) <=> R >= min(k, n//2):", c, "instances checked")
    c = check_epsilon()
    print("  N <= (1-eps)s + C => R >= n//2 + eps s - C:", c, "instances checked")
    print()
    print("Part B: saturated profiles (pair count holds, N >> s)")
    print("   n   k   R   N   s   N-max(s,0)")
    worst = None
    for (n, k, R, N, s) in check_saturation():
        v = N - max(s, 0)
        if worst is None or v > worst[0]:
            worst = (v, n, k, R, N, s)
        if n <= 15 or n % 10 == 1:
            print("  %3d %3d %3d %3d %3d   %d" % (n, k, R, N, s, v))
    print("  max violation of W by a saturated profile: N-max(s,0) =",
          worst[0], "at n,k,R,N,s =", worst[1:])
    print()
    print("Part C: the isosceles identity does not close the window either")
    for n in (11, 31, 51):
        t = n // 2
        need = (t - 1) * (n + 4)
        budget = n * (n - 1)
        print("  n=%3d: saturated profile needs I >= %5d; proved convex bound"
              " I <= %5d; margin %d" % (n, need, budget, budget - need))


if __name__ == "__main__":
    main()
