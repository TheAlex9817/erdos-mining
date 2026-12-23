#!/usr/bin/env python3
"""Independent brute-force reference for the Grimm audit (small K, small n).

For every start n <= N and block length K:
  * factor n+1..n+K by trial division,
  * test Hall's condition exactly (Kuhn's bipartite matching),
  * check Lemma 1: if there is no matching then some member divides
    lcm(1..K-1),
  * flag any all-composite window without a matching (a counterexample),
  * count windows with >= 2 K-smooth members and compare them with the
    windows dumped by the C audit.

Usage: python3 brute_check.py K N [smooth_windows.txt]
"""

import os
import sys
from math import gcd


def primes_upto(n):
    sieve = bytearray([1]) * (n + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, int(n ** 0.5) + 1):
        if sieve[i]:
            sieve[i * i::i] = b"\x00" * len(sieve[i * i::i])
    return [i for i in range(n + 1) if sieve[i]]


def factor_primes(m, small):
    out = set()
    for p in small:
        if p * p > m:
            break
        if m % p == 0:
            out.add(p)
            while m % p == 0:
                m //= p
    if m > 1:
        out.add(m)
    return out


def has_matching(masks):
    match = {}

    def try_k(v, seen):
        for p in masks[v]:
            if p in seen:
                continue
            seen.add(p)
            if p not in match or try_k(match[p], seen):
                match[p] = v
                return True
        return False

    return all(try_k(v, set()) for v in range(len(masks)))


def main():
    K, N = int(sys.argv[1]), int(sys.argv[2])
    dump_path = sys.argv[3] if len(sys.argv) > 3 else None
    ps = primes_upto(N + K + 2)
    pset = set(ps)
    L = 1
    for m in range(2, K):
        L = L * m // gcd(L, m)

    failing, counterexamples, twoplus = [], [], {}
    for n in range(1, N + 1):
        ms = list(range(n + 1, n + K + 1))
        factors = [factor_primes(m, ps) for m in ms]
        ok = has_matching(factors)
        all_comp = all(m not in pset and m > 1 for m in ms)
        if not ok:
            failing.append(n)
            if all_comp:
                counterexamples.append(n)
        cnt = sum(1 for fs in factors if all(p < K for p in fs))
        if cnt >= 2:
            twoplus[n] = (cnt, tuple(sorted(tuple(sorted(fs)) for fs in factors)))

    bad_lemma = [n for n in failing
                 if not any(L % (n + i) == 0 for i in range(1, K + 1))]
    print("K=%d N=%d L=%d" % (K, N, L))
    print("failing starts (no matching):", len(failing))
    print("COUNTEREXAMPLES (all composite, no matching):", len(counterexamples),
          counterexamples[:5])
    print("failing starts containing no divisor of L:", len(bad_lemma),
          bad_lemma[:5])
    print("windows with >=2 K-smooth members:", len(twoplus))

    if dump_path and os.path.exists(dump_path):
        mism, seen = 0, set()
        with open(dump_path) as fh:
            for line in fh:
                parts = line.split()
                n, cnt = int(parts[0]), int(parts[1])
                seen.add(n)
                if n > N:
                    continue
                exp = twoplus.get(n)
                if exp is None or exp[0] != cnt:
                    mism += 1
        extra = [n for n in twoplus if n <= N and n not in seen]
        print("dumped vs brute >=2-smooth mismatches:", mism,
              "missing from dump:", len(extra))
    return 0


if __name__ == "__main__":
    sys.exit(main())
