"""Corrected structural reduction for Erdos #132.

Repairs "Theorem A" of ../structural/README.md; see ../structural/ERRATUM.md.
Pure integer arithmetic, no external input.

Notation
  A       finite set of n >= 3 points in the plane
  k       number of distinct distances realised by A
  m_s     multiplicity (number of pairs) of the s-th distance class
  D       diameter of A,   m_D = m(D)
  rare    1 <= m <= n
  g(k)    maximum size of a planar k-distance set

The reduction, each step with its exact hypothesis
  S1  Hopf-Pannwitz [literature]        m_D <= n.
  S2  definition + S1                 if A has exactly one rare class, it is
                                      D and every other class has m_s >= n+1.
  S3  counting, using S2 and m_D >= 1  C(n,2) = m_D + sum_{s != D} m_s
                                      >= 1 + (k-1)(n+1), i.e. 2k <= n.
  S4  definition of g(k)              n <= g(k).
  S5  S3 + S4                         a counterexample satisfies 2k <= n <= g(k).

What does NOT follow: k >= n/2.  The old proof used the upper bound
m_D <= n as if m_D = n.  The exact refutations are printed in section F.
"""

from fractions import Fraction

N = 400


def C2(n):
    return n * (n - 1) // 2


def counting_allows(n, k):
    """Can the counting step S3 hold for this (n, k)?"""
    return 1 + (k - 1) * (n + 1) <= C2(n)


def max_mD(n, k):
    """Largest diameter multiplicity compatible with S2 and the pair count."""
    return min(n, C2(n) - (k - 1) * (n + 1))


def old_upper_claim(n, k):
    """The step the old Theorem A used: C(n,2) <= n + (k-1)(n+1)."""
    return C2(n) <= n + (k - 1) * (n + 1)


def profiles(n, k):
    """All multisets (m_D; m_1..m_{k-1}) with 1 <= m_D <= max_mD(n,k),
    m_s >= n+1 and total C(n,2); sorted tuples, descending."""
    out = []
    for mD in range(1, max_mD(n, k) + 1):
        extra = C2(n) - mD - (k - 1) * (n + 1)
        if extra < 0:
            continue

        def rec(left, slots, cur):
            if slots == 0:
                if left == 0:
                    out.append(tuple(sorted([mD] + [n + 1 + e for e in cur],
                                            reverse=True)))
                return
            for e in range(left + 1):
                if cur and e > cur[-1]:
                    continue
                rec(left - e, slots - 1, cur + [e])

        rec(extra, k - 1, [])
    return sorted(set(out))


def main():
    print("Corrected reduction: exact integer checks")
    print()

    for n in range(1, N + 1):
        assert 2 * (C2(n) - 1) == (n - 2) * (n + 1)
    print("A. identity C(n,2) - 1 = (n-2)(n+1)/2  (n <= %d): OK" % N)
    print("   hence 1+(k-1)(n+1) <= C(n,2)  <=>  k <= n/2.")

    for n in range(3, N + 1):
        for k in range(1, n // 2 + 2):
            assert counting_allows(n, k) == (2 * k <= n)
    print("B. S3 holds exactly for 2k <= n (n <= %d): OK" % N)

    ks = {}
    for n in range(3, N + 1):
        ks[n] = [k for k in range(1, n // 2 + 1) if n <= 2 * k + 1]
        assert ks[n] == [n // 2], (n, ks[n])
    print("C. with only g(k) >= 2k+1, every n leaves exactly k = n//2.")

    for n in range(4, N + 1, 2):
        k = n // 2
        assert max_mD(n, k) == 1 and 1 + (k - 1) * (n + 1) == C2(n)
    print("D. n = 2k: forced profile (1, n+1, ..., n+1): OK (n <= %d)" % N)

    for n in range(5, N + 1, 2):
        k = (n - 1) // 2
        assert max_mD(n, k) == (n + 3) // 2
        assert (n + 3) // 2 + (k - 1) * (n + 1) == C2(n)
    print("E. n = 2k+1: m_D <= (n+3)/2; equality forces all others = n+1: OK")

    for n in range(5, N + 1):
        for k in range(1, n // 2):
            assert max_mD(n, k) == n
    print("F. k < n//2: m_D can be as large as n; no profile is forced.")

    bad = [(n, k) for n in range(3, 13) for k in range(1, n // 2 + 1)
           if not old_upper_claim(n, k)]
    print("G. the old step C(n,2) <= n+(k-1)(n+1) is FALSE at (n,k):")
    print("   ", bad)
    print("   e.g. (10,4): C=45 > 43 = 10+3*11;  (12,5): C=66 > 64 = 12+4*13.")
    print("   (12,5) satisfies the correct constraints (5 <= 6, 12 <= g(5)=12")
    print("   [LITERATURA: Erdos-Fishburn, Shinohara]), so it is NOT excluded.")

    print("H. corrected corollary: if k = n//2 then n <= g(k) is automatic")
    print("   from g(k) >= 2k+1; if k < n//2 it is NOT (e.g. (12,5) needs")
    print("   g(5) >= 12).  The old 'vacuous' corollary is withdrawn.")

    print("I. admissible profiles for the first open pairs:")
    for (n, k) in [(10, 5), (11, 5), (12, 5), (12, 6)]:
        ps = profiles(n, k)
        print("   (n,k) = (%d,%d): %d profile(s); m_D in [1,%d]"
              % (n, k, len(ps), max_mD(n, k)))
        if len(ps) <= 12:
            for p in ps:
                rare = [m for m in p if 1 <= m <= n]
                print("      %-30s rare classes = %d" % (p, len(rare)))

    print("J. controls n=3, n=4 (the two known counterexamples):")
    print("   n=3: k=1=3//2, profile (3): equilateral triangle.")
    print("   n=4: k=2=4//2, profile (5,1): glued equilateral triangles.")
    assert (3,) in profiles(3, 1)
    assert (5, 1) in profiles(4, 2)

    print("K. number of admissible profiles at the boundary and one step below:")
    for n in [10, 11, 12, 13, 14, 15, 16, 17]:
        k0 = n // 2
        print("   n=%2d: k=%2d -> %4d profiles   k=%2d -> %5d profiles"
              % (n, k0, len(profiles(n, k0)), k0 - 1,
                 len(profiles(n, k0 - 1))))
    print()
    print("Done.")


if __name__ == "__main__":
    main()
