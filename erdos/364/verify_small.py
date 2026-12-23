#!/usr/bin/env python3
"""Definition-level check on a small range: smallest-prime-factor sieve.

For every n <= N this factors n through a smallest-prime-factor sieve and
applies the definition of powerful directly (every exponent >= 2).  It then
prints the count and the SHA-256 of the canonical little-endian uint64
stream, which hashstream.py also reports for the C implementations.

Usage: ./verify_small.py N            (N <= 10^8)
       ./verify_small.py N --runs     also print the runs
"""
import hashlib
import sys


def main():
    N = int(sys.argv[1])
    show_runs = "--runs" in sys.argv[2:]
    if N > 10**8:
        sys.exit("error: N must be <= 10^8")
    spf = list(range(N + 1))
    i = 2
    while i * i <= N:
        if spf[i] == i:
            for j in range(i * i, N + 1, i):
                if spf[j] == j:
                    spf[j] = i
        i += 1
    h = hashlib.sha256()
    count = 0
    runs = []
    run_start = run_len = 0
    prev = 0
    for n in range(1, N + 1):
        m = n
        ok = True
        while m > 1:
            p = spf[m]
            e = 0
            while m % p == 0:
                m //= p
                e += 1
            if e < 2:
                ok = False
                break
        if not ok:
            continue
        if run_len and n == prev + 1:
            run_len += 1
        else:
            if run_len >= 2:
                runs.append((run_start, prev, run_len))
            run_start, run_len = n, 1
        prev = n
        count += 1
        h.update(n.to_bytes(8, "little"))
    if run_len >= 2:
        runs.append((run_start, prev, run_len))
    if show_runs:
        for a, b, l in runs:
            print(f"run: start={a} end={b} len={l}", file=sys.stderr)
    print(f"count: {count}")
    print(f"sha256 final: {h.hexdigest()}")


if __name__ == "__main__":
    main()
