#!/usr/bin/env python3
"""Exact direct check of the small-start range for the fixed-length Grimm audit.

For every start n <= X and every k <= K such that n+1..n+k are all composite,
test Hall's condition exactly.  Combined with grimm_audit (which covers every
n whose block could hide a divisor of L_K) this closes the range below the
largest matching failure found by the audit.

Usage: python3 direct_check.py K X
"""

import sys

from brute_check import factor_primes, has_matching, primes_upto


def main():
    K, X = int(sys.argv[1]), int(sys.argv[2])
    ps = primes_upto(X + K + 2)
    pset = set(ps)
    bad = 0
    maxrun = 0
    runs = 0
    for n in range(1, X + 1):
        ms = list(range(n + 1, n + K + 1))
        if all(m not in pset and m > 1 for m in ms):
            runs += 1
            factors = [factor_primes(m, ps) for m in ms]
            if not has_matching(factors):
                print("COUNTEREXAMPLE at n =", n)
                bad += 1
    # the same check for every shorter block inside each maximal composite run
    n = 2
    while n <= X + K:
        if n in pset:
            n += 1
            continue
        a = n
        while n + 1 not in pset and n + 1 <= X + K:
            n += 1
        b = n
        maxrun = max(maxrun, b - a + 1)
        for start in range(a - 1, min(b, X + K) - 1):
            for k in range(2, min(K, b - start) + 1):
                ms = list(range(start + 1, start + k + 1))
                factors = [factor_primes(m, ps) for m in ms]
                if not has_matching(factors):
                    print("SHORT COUNTEREXAMPLE at n =", start, "k =", k)
                    bad += 1
        n = b + 1
    print("K=%d X=%d: length-K all-composite windows in range: %d, "
          "counterexamples: %d, longest composite run: %d"
          % (K, X, runs, bad, maxrun))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
