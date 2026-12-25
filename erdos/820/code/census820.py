#!/usr/bin/env python3
"""Exact census of n with H(n) = 3, i.e. gcd(2^n - 1, 3^n - 1) = 1.

Method:
  1. For every odd prime p <= witness_limit (p != 3), compute
     ord_p(2) and ord_p(3), and L_p = lcm(ord_p(2), ord_p(3)).
     Every multiple n of L_p satisfies p | 2^n - 1 and p | 3^n - 1, so
     gcd(2^n - 1, 3^n - 1) > 1. Such n are marked with witness p.
  2. For every n not marked, compute gcd(2^n - 1, 3^n - 1) exactly with
     GMP (loaded through ctypes; no gmpy2 or GMP headers required).

Output (TSV):
  good file:  one n per line, for gcd = 1.
  excluded file: n<TAB>kind<TAB>witness
                 kind=small_prime, witness=p
                 kind=exact_gcd, witness=<bit length of gcd>

This is exact: a marked n is genuinely non-coprime, and an unmarked n is
decided by the exact GMP gcd.
"""
import argparse
import ctypes
import ctypes.util
import math
import sys
import time


class MPZ(ctypes.Structure):
    _fields_ = [
        ("_mp_alloc", ctypes.c_int),
        ("_mp_size", ctypes.c_int),
        ("_mp_d", ctypes.c_void_p),
    ]


def load_gmp():
    name = ctypes.util.find_library("gmp") or "libgmp.so.10"
    lib = ctypes.CDLL(name)
    lib.__gmpz_init.argtypes = [ctypes.c_void_p]
    lib.__gmpz_clear.argtypes = [ctypes.c_void_p]
    lib.__gmpz_ui_pow_ui.argtypes = [ctypes.c_void_p, ctypes.c_ulong, ctypes.c_ulong]
    lib.__gmpz_sub_ui.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_ulong]
    lib.__gmpz_gcd.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p]
    lib.__gmpz_cmp_ui.argtypes = [ctypes.c_void_p, ctypes.c_ulong]
    lib.__gmpz_cmp_ui.restype = ctypes.c_int
    lib.__gmpz_sizeinbase.argtypes = [ctypes.c_void_p, ctypes.c_int]
    lib.__gmpz_sizeinbase.restype = ctypes.c_size_t
    return lib


def prime_sieve(limit):
    sieve = bytearray(b"\x01") * (limit + 1)
    if limit >= 0:
        sieve[0] = 0
    if limit >= 1:
        sieve[1] = 0
    r = int(limit ** 0.5) + 1
    for i in range(2, r):
        if sieve[i]:
            start = i * i
            sieve[start:limit + 1:i] = b"\x00" * (((limit - start) // i) + 1)
    return [i for i in range(2, limit + 1) if sieve[i]]


def spf_sieve(limit):
    spf = list(range(limit + 1))
    for i in range(2, int(limit ** 0.5) + 1):
        if spf[i] == i:
            for j in range(i * i, limit + 1, i):
                if spf[j] == j:
                    spf[j] = i
    return spf


def mult_order(base, p, spf):
    """Multiplicative order of base modulo prime p, using spf for p-1."""
    d = p - 1
    x = p - 1
    while x > 1:
        q = spf[x]
        while x % q == 0:
            x //= q
        while d % q == 0 and pow(base, d // q, p) == 1:
            d //= q
    return d


def build_witnesses(start, end, limit):
    """Return array witness where witness[n-start] = p if n marked, else 0."""
    primes = prime_sieve(limit)
    spf = spf_sieve(limit)
    witness = [0] * (end - start + 1)
    for p in primes:
        if p == 2 or p == 3:
            continue
        o2 = mult_order(2, p, spf)
        o3 = mult_order(3, p, spf)
        L = o2 // math.gcd(o2, o3) * o3
        if L > end:
            continue
        first = ((start + L - 1) // L) * L
        for n in range(first, end + 1, L):
            idx = n - start
            if witness[idx] == 0:
                witness[idx] = p
    return witness


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, required=True)
    ap.add_argument("--witness-limit", type=int, default=200000)
    ap.add_argument("--good-out", required=True)
    ap.add_argument("--excluded-out", required=True)
    args = ap.parse_args()

    t0 = time.time()
    start, end = args.start, args.end
    witness = build_witnesses(start, end, args.witness_limit)
    t1 = time.time()
    print(
        f"witness sieve [{start},{end}] limit={args.witness_limit}: "
        f"{sum(1 for w in witness if w)} marked, {round(t1 - t0, 3)} s",
        flush=True,
    )

    lib = load_gmp()
    a, b, g = MPZ(), MPZ(), MPZ()
    lib.__gmpz_init(ctypes.byref(a))
    lib.__gmpz_init(ctypes.byref(b))
    lib.__gmpz_init(ctypes.byref(g))

    good = []
    excluded_lines = []
    checked = 0
    for n in range(start, end + 1):
        w = witness[n - start]
        if w:
            excluded_lines.append(f"{n}\tsmall_prime\t{w}")
            continue
        checked += 1
        lib.__gmpz_ui_pow_ui(ctypes.byref(a), 2, n)
        lib.__gmpz_sub_ui(ctypes.byref(a), ctypes.byref(a), 1)
        lib.__gmpz_ui_pow_ui(ctypes.byref(b), 3, n)
        lib.__gmpz_sub_ui(ctypes.byref(b), ctypes.byref(b), 1)
        lib.__gmpz_gcd(ctypes.byref(g), ctypes.byref(a), ctypes.byref(b))
        if lib.__gmpz_cmp_ui(ctypes.byref(g), 1) == 0:
            good.append(n)
        else:
            bits = lib.__gmpz_sizeinbase(ctypes.byref(g), 2)
            excluded_lines.append(f"{n}\texact_gcd\tbits={bits}")
    lib.__gmpz_clear(ctypes.byref(a))
    lib.__gmpz_clear(ctypes.byref(b))
    lib.__gmpz_clear(ctypes.byref(g))

    with open(args.good_out, "w") as f:
        for n in good:
            f.write(f"{n}\n")
    with open(args.excluded_out, "w") as f:
        for line in excluded_lines:
            f.write(line + "\n")

    t2 = time.time()
    print(
        f"range [{start},{end}]: good={len(good)} excluded={len(excluded_lines)} "
        f"exact_gcd_checks={checked} witness_time={round(t1 - t0, 3)}s "
        f"gcd_time={round(t2 - t1, 3)}s total={round(t2 - t0, 3)}s",
        flush=True,
    )


if __name__ == "__main__":
    main()
