#!/usr/bin/env python3
"""
Structural checks around the Erdős–Straus partial certificate.

These are exact, self-contained arithmetic facts reported alongside the
main range verification:

  1. Reduction precondition: every integer n with 2 < n <= LIMIT either
     is divisible by 4 or has an odd prime factor.  (Together with the
     scaling lemma this is what lets the prime certificate cover all n.)

  2. Mordell's residue set by CRT: among the classes n ≡ 1 (mod 24),
     those with n mod 5 NOT in {0,2,3} and n mod 7 NOT in {0,3,5,6}
     are exactly {1, 121, 169, 289, 361, 529} mod 840.  The two filter
     sets are Salez's S_5 and S_7 (as quoted in the literature); this
     script verifies only the CRT arithmetic, not the filters.

  3. Negative control: n = 1 and n = 2 (outside the conjecture's n > 2)
     have no solution in distinct positive integers, by an exhaustive
     exact search over the full x-range, while n = 3 has one.  This
     shows the same arithmetic that finds witnesses can also certify
     their absence on a complete range.

  4. Prime-class split: among primes p ≡ 1 (mod 24) up to LIMIT, how
     many fall in the six Mordell classes and how many in the other 29
     classes (exact counts).

Usage: python3 structural_checks.py [--limit 10000000]
"""
import argparse
import sys

from verify242 import sieve_flags, brute_counts, check_equation


def reduction_precondition(limit):
    # smallest prime factor sieve (O(limit log log limit)), 4 bytes per entry
    from array import array
    spf = array("I", range(limit + 1))
    i = 2
    while i * i <= limit:
        if spf[i] == i:
            for j in range(i * i, limit + 1, i):
                if spf[j] == j:
                    spf[j] = i
        i += 1
    for n in range(3, limit + 1):
        if n % 4 == 0:
            continue
        m = n
        while m % 2 == 0:
            m //= 2
        if m == 1:
            return False, n
    return True, limit


def mordell_crt():
    R = sorted(r for r in range(840)
               if r % 24 == 1 and r % 5 not in (0, 2, 3) and r % 7 not in (0, 3, 5, 6))
    return R


def negative_control():
    out = {}
    for n in (1, 2, 3):
        out[n] = brute_counts(n)
    return out


def prime_split(limit):
    flags = sieve_flags(limit)
    bad = {1, 121, 169, 289, 361, 529}
    nbad = ngood = 0
    for p in range(2, limit + 1):
        if flags[p] and p % 24 == 1:
            if p % 840 in bad:
                nbad += 1
            else:
                ngood += 1
    return nbad, ngood


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=10_000_000)
    args = ap.parse_args()

    ok, n = reduction_precondition(args.limit)
    if not ok:
        print("FAIL: n=%d is neither divisible by 4 nor has an odd prime factor" % n)
        return 1
    print("1. reduction precondition holds for every 2 < n <= %d" % args.limit)

    R = mordell_crt()
    print("2. CRT classes n≡1 (mod 24), n mod 5 ∉ {0,2,3}, n mod 7 ∉ {0,3,5,6}: %s" % R)
    if R != [1, 121, 169, 289, 361, 529]:
        print("FAIL: does not reproduce Mordell's set")
        return 1
    print("   equals Mordell's published set {1,121,169,289,361,529} mod 840 (filters cited, CRT checked here)")

    ctl = negative_control()
    if ctl[1][0] != 0 or ctl[2][0] != 0:
        print("FAIL: unexpected solution for n=1 or n=2: %s" % ctl)
        return 1
    if ctl[3][0] < 1 or not check_equation(3, *ctl[3][1]):
        print("FAIL: n=3 control: %s" % (ctl[3],))
        return 1
    print("3. negative control: n=1 -> 0 solutions, n=2 -> 0 solutions, n=3 -> %d (first %s)"
          % (ctl[3][0], ctl[3][1]))

    nbad, ngood = prime_split(args.limit)
    print("4. primes p≡1 (mod 24) <= %d: %d in the six Mordell classes, %d in the other 29"
          % (args.limit, nbad, ngood))
    return 0


if __name__ == "__main__":
    sys.exit(main())
