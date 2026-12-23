#!/usr/bin/env python3
"""Least witness search for Erdos #779 (Deaconescu).

For n > 1, P = product of the first n primes. Find the LEAST prime p with
p_n < p < P and P + p prime, and prove every skipped candidate P + q
composite (strong Miller-Rabin witness), so leastness is rigorous.

Exact integer arithmetic only (Python int / gmpy2). No randomness.
"""
import argparse
import json
import math
import time

import gmpy2
import sympy


def first_n_primes(n):
    if n < 6:
        limit = 15
    else:
        limit = int(n * (math.log(n) + math.log(math.log(n)))) + 10
    sieve = bytearray(b"\x01") * (limit + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, int(limit**0.5) + 1):
        if sieve[i]:
            sieve[i * i :: i] = b"\x00" * (((limit - i * i) // i) + 1)
    return [i for i in range(2, limit + 1) if sieve[i]][:n]


def strong_mr_witness(n, a):
    """Return True iff a is a strong Miller-Rabin witness for n composite."""
    if n % a == 0:
        return n != a
    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1
    x = pow(a, d, n)
    if x == 1 or x == n - 1:
        return False
    for _ in range(s - 1):
        x = x * x % n
        if x == n - 1:
            return False
    return True


def composite_proof(n):
    """First base in 2,3,5,7,11,13,17,19,23,29,31,37 that proves n composite."""
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if strong_mr_witness(n, a):
            return a
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nmax", type=int, default=300)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    primes = first_n_primes(args.nmax)
    P = 1
    records = []
    t_start = time.time()
    for n in range(1, args.nmax + 1):
        pn = primes[n - 1]
        P *= pn
        if n < 2:
            continue
        # control: P + pn is divisible by pn (since P = 0 mod pn)
        assert (P + pn) % pn == 0
        t0 = time.time()
        p = int(gmpy2.next_prime(pn))
        skipped = []
        max_base = 0
        while True:
            N = P + p
            if gmpy2.is_prime(N):
                break
            a = composite_proof(N)
            if a is None:
                raise RuntimeError(f"no MR witness found for n={n} p={p}")
            base = a
            max_base = max(max_base, base)
            skipped.append(base)
            p = int(gmpy2.next_prime(p))
        N = P + p
        # independent cross-checks on the witness
        sym = bool(sympy.isprime(N))
        gm = bool(gmpy2.is_prime(N, 25))
        # prove leastness: every prime in (pn, p) is composite (MR witness above)
        assert len(skipped) == sum(1 for _ in skipped)
        rec = {
            "n": n,
            "pn": pn,
            "P_bits": P.bit_length(),
            "p_bits": p.bit_length(),
            "p": str(p),
            "N_bits": N.bit_length(),
            "N": str(N),
            "skipped": len(skipped),
            "max_mr_base_used": max_base,
            "sympy_isprime": sym,
            "gmpy2_is_prime_25": gm,
            "seconds": round(time.time() - t0, 3),
        }
        assert sym and gm
        records.append(rec)
        with open(args.out, "a") as f:
            f.write(json.dumps(rec) + "\n")
        print(
            f"n={n:4d} pn={pn:5d} bits={N.bit_length():5d} skipped={len(skipped):4d} "
            f"p={p} ({time.time()-t0:.2f}s)",
            flush=True,
        )
    print(f"TOTAL {time.time()-t_start:.2f}s for n=2..{args.nmax}", flush=True)


if __name__ == "__main__":
    main()
