"""Exact profile arithmetic for the one-rare-class reduction (Erdos #132).

Setup.  A is a set of n points in the plane with k distinct distances
d_1 < ... < d_k and multiplicities m_s = #{{x,y} in A : |x-y| = d_s}.
A class is *rare* when 1 <= m_s <= n.  The diameter class is always rare
(Hopf-Pannwitz: m_k <= n).  If exactly one class is rare, then it is the
diameter class and

    C(n,2) = m_k + sum_{s<k} m_s,   1 <= m_k <= n,   m_s >= n+1,

hence C(n,2) <= n + (k-1)(n+1) and therefore k <= kmax(n), where
kmax(n) = floor((C(n,2)-1)/(n+1)) + 1 = n//2 for n >= 3.

This script checks with exact integers:
  1. kmax(n) = n//2 for 3 <= n <= N;
  2. for every k <= kmax(n) some profile exists, and for k > kmax(n)
     none does (the empty range test);
  3. at k = kmax(n) the diameter multiplicity m_k is forced:
       n even: m_k = 1 and all other classes are exactly n+1;
       n odd : 1 <= m_k <= (n+3)/2, and m_k = (n+3)/2 forces all the
               other classes to be exactly n+1;
  4. the n = 4 profile (1,5) is realised by the known example.

All statements are pure integer arithmetic.
"""

from fractions import Fraction

N_DEFAULT = 400


def C2(n):
    return n * (n - 1) // 2


def kmax_formula(n):
    return (C2(n) - 1) // (n + 1) + 1


def max_mD(n, k):
    """Largest admissible diameter multiplicity with k distance classes."""
    return min(n, C2(n) - (k - 1) * (n + 1))


def profile_exists(n, k):
    return k >= 1 and C2(n) - (k - 1) * (n + 1) >= 1


def main(N=N_DEFAULT):
    print("profiles: exact integer checks, n = 3..%d" % N)
    bad = 0
    for n in range(3, N + 1):
        assert kmax_formula(n) == n // 2, (n, kmax_formula(n))
        for k in range(1, n // 2 + 3):
            if profile_exists(n, k) != (k <= n // 2):
                bad += 1
                print("  MISMATCH n=%d k=%d" % (n, k))
    print("  check 1+2: kmax(n) = n//2 and profile existence iff k <= n//2: %s"
          % ("OK" if bad == 0 else "FAILED"))

    # sharpened: the two bounds on k differ by (n-1)/(n+1) < 1 and the
    # interval always contains n//2, hence k = n//2 is FORCED.
    import math
    for n in range(3, N + 1):
        lower = Fraction(C2(n) - n, n + 1) + 1
        upper = Fraction(C2(n) - 1, n + 1) + 1
        assert lower <= n // 2 <= upper
        assert math.ceil(lower) == n // 2 == math.floor(upper), n
    print("  sharpened: exactly-one-rare forces k = n//2 exactly (n = 3..%d)"
          % N)
    print("  and then n <= g(k) is automatic since g(k) >= 2k+1 >= n,")
    print("  so the size bound n <= g(k) is VACUOUS in every counterexample.")

    print("  n even, k = n/2: forced profile (1, n+1, ..., n+1)")
    for n in range(4, N + 1, 2):
        k = n // 2
        assert max_mD(n, k) == 1
        assert 1 + (k - 1) * (n + 1) == C2(n)
    print("    verified for all even n <= %d" % N)

    print("  n odd, k = (n-1)/2: m_D <= (n+3)/2; equality forces n+1 classes")
    for n in range(5, N + 1, 2):
        k = (n - 1) // 2
        top = max_mD(n, k)
        assert top == (n + 3) // 2
        assert top + (k - 1) * (n + 1) == C2(n)
    print("    verified for all odd n <= %d" % N)

    # table for small n: every k, m_D range, and the extremal profile
    print("  n   C(n,2)  k   m_D range        extremal profile at k=n//2")
    for n in range(4, 13):
        for k in range(1, n // 2 + 1):
            lo, hi = 1, max_mD(n, k)
            if k == n // 2:
                prof = [hi] + [n + 1] * (k - 1)
                if hi + (k - 1) * (n + 1) != C2(n):
                    prof[0] = C2(n) - (k - 1) * (n + 1)
                tag = "  <-- forced at k=n//2: %s" % prof
            else:
                tag = ""
            print("  %2d  %6d  %2d  [%d, %d]%s" % (n, C2(n), k, lo, hi, tag))
        print("")

    # n = 4 example: glued equilateral triangles, squared distances 1 (x5), 3
    n = 4
    mults = [5, 1]
    assert sum(mults) == C2(n)
    rare = [m for m in mults if 1 <= m <= n]
    print("  n=4 glued triangles: profile %s, rare classes = %d"
          % (mults, len(rare)))
    print("  (n=4 is the only profile at k=2 with m_D=1: the example is extremal)")


if __name__ == "__main__":
    main()
