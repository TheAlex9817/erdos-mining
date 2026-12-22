#!/usr/bin/env python3
"""Probe witness-prime distribution for the #699 sweep (does not modify src)."""
import sys
from bisect import bisect_left, bisect_right

SRC = "/home/alexis/Documentos/git/General/erdos/699/src"
sys.path.insert(0, SRC)
from search699 import (ceil_sqrt, largest_prime_factor_array,  # noqa: E402
                       prev_prime_array, primes_up_to)


def vp_legendre(n, k, p):
    """v_p(C(n,k)) by Legendre (exact)."""
    v = 0
    q = p
    while q <= n:
        v += n // q - k // q - (n - k) // q
        q *= p
    return v


def main(J=200):
    Nmax = J * J
    primes = primes_up_to(Nmax + 1)
    prev = prev_prime_array(Nmax, primes)
    lpf = largest_prime_factor_array(Nmax, primes)
    triples = 0
    tot_tests = 0
    max_tests = 0
    hist = {}
    no_witness = []
    for n in range(4, Nmax + 1):
        h = n - prev[n]
        jlo = max(2, ceil_sqrt(n))
        jhi = min(J, n // 2)
        if jlo > jhi:
            continue
        j0 = max(jlo, lpf[n], lpf[n - 1])
        if j0 > jhi:
            continue
        for j in range(j0, jhi + 1):
            if h < 1:
                continue
            imax = min(j - 1, h)
            if imax < 2:
                continue
            r = 2
            while r <= imax and lpf[n - r] <= j:
                r += 1
            hi_i = min(imax, r)
            p_hi = bisect_right(primes, j)
            for i in range(2, hi_i + 1):
                triples += 1
                p_lo = bisect_left(primes, i)
                t = 0
                found = False
                for idx in range(p_lo, p_hi):
                    p = primes[idx]
                    t += 1
                    if vp_legendre(n, i, p) and vp_legendre(n, j, p):
                        found = True
                        break
                tot_tests += t
                hist[t] = hist.get(t, 0) + 1
                if t > max_tests:
                    max_tests = t
                if not found:
                    no_witness.append((n, i, j))
    print(f"J={J}: checked triples={triples}, prime tests={tot_tests}, "
          f"avg={tot_tests / max(triples, 1):.2f}, max={max_tests}, "
          f"no-witness={len(no_witness)}")
    print("test histogram (tests: count):", dict(sorted(hist.items())[:20]))
    print("no-witness sample:", no_witness[:10])
    return 0


if __name__ == "__main__":
    sys.exit(main(int(sys.argv[1]) if len(sys.argv) > 1 else 200))
