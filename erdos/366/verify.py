#!/usr/bin/env python3
"""Independent certification for Erdos #366 results.

Deliberately shares no code with sweep.py / sweep.c: numbers are
factored by plain trial division and the k-full property is decided
from the explicit exponents, then cross-checked against the
a^2 b^3 / a^3 b^4 c^5 representations.

Usage:
  python3 verify.py            certify the documented control pairs
  python3 verify.py N          certify a claimed witness pair (N, N+1)
"""

import sys


def factor_trial(n):
    """Full factorization by trial division (independent code path)."""
    f = {}
    d = 2
    while d * d <= n:
        while n % d == 0:
            f[d] = f.get(d, 0) + 1
            n //= d
        d += 1 if d == 2 else 2
    if n > 1:
        f[n] = f.get(n, 0) + 1
    return f


def fmt(f):
    return " * ".join("%d^%d" % (p, e) for p, e in sorted(f.items()))


def k_full_from_factors(f, k):
    return all(e >= k for e in f.values())


def find_representation(n, k):
    """Exhaustive small search for n = prod p_i^(e_i) with exponents of
    the given form: k=2 -> a^2 b^3, k=3 -> a^3 b^4 c^5."""
    if k == 2:
        b = 1
        while b ** 3 <= n:
            r = n // b ** 3 if n % b ** 3 == 0 else 0
            if r:
                a = int(round(r ** 0.5))
                for aa in (max(a - 1, 0), a, a + 1):
                    if aa * aa == r:
                        return "%d^2 * %d^3" % (aa, b)
            b += 1
        return None
    if k == 3:
        for c in range(1, int(n ** 0.2) + 2):
            if n % c ** 5:
                continue
            m = n // c ** 5
            for b in range(1, int(m ** 0.25) + 2):
                if m % b ** 4:
                    continue
                r = m // b ** 4
                a = int(round(r ** (1 / 3)))
                for aa in (max(a - 1, 0), a, a + 1):
                    if aa ** 3 == r:
                        return "%d^3 * %d^4 * %d^5" % (aa, b, c)
        return None
    raise ValueError(k)


def certify(n, k1, k2, note):
    print("pair (%d, %d): expect n %d-full and n+1 %d-full   [%s]"
          % (n, n + 1, k1, k2, note))
    ok = True
    for m, k in ((n, k1), (n + 1, k2)):
        f = factor_trial(m)
        full = k_full_from_factors(f, k)
        rep = find_representation(m, k) if full else None
        print("  %d = %s   exponents >= %d: %-5s  representation: %s"
              % (m, fmt(f), k, full, rep if full else "-"))
        if full and rep is None:
            print("  !! representation not found: internal inconsistency")
            ok = False
        if not full:
            print("  !! expected %d-full" % k)
            ok = False
    return ok


def main():
    ok = True
    ok &= certify(8, 3, 2, "documented in survey page 366: 8 is 3-full, 9 is 2-full")
    ok &= certify(12167, 3, 2, "documented: 12167=23^3, 12168=2^3*3^2*13^2")
    ok &= certify(288, 2, 2, "Golomb consecutive powerful pair")
    if len(sys.argv) > 1:
        n = int(sys.argv[1])
        ok &= certify(n, 2, 3, "claimed witness: n 2-full, n+1 3-full")
    print("CERTIFIED" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
