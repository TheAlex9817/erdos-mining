#!/usr/bin/env python3
"""verify672.py -- independent big-integer verifier for Erdos problem #672.

This does NOT use the exponent-gcd criterion of search672.c as its primary
test.  It decides "is P a perfect power" with exact big-integer arithmetic:

    P = b^m for some m >= 2  <=>  for some PRIME q <= bit_length(P),
                                  integer q-th root of P, raised to q, is P.

Every perfect power has a prime exponent (if m = q*s with q prime then
P = (b^s)^q), so testing prime exponents up to bit_length(P) is complete.
Integer roots are computed by Newton iteration in Python big ints and then
corrected by exact multiplication.

Modes:
  box N D KMIN KMAX        exhaustive, unpruned, big-int criterion; prints hits
  tuple n d k g            check one fixed tuple (g = expected exponent gcd)
  hits FILE                verify every line of a hits file
  sample N D KMIN KMAX COUNT SEED
                           random primitive APs, big-int criterion
  counts OUTDIR N D        recompute counts_d.txt / summary_k.txt aggregates
  frontier N D K BOUND     count primitive length-K APs in the box with
                           largest term n+(K-1)d at or above BOUND

Exit code 0 on success, 1 on any failed check.
"""

import os
import random
import sys
from math import gcd, isqrt

FAILS = 0
QUIET = os.environ.get("VERIFY_QUIET") == "1"


def check(cond, msg):
    global FAILS
    if not cond:
        FAILS += 1
    if not cond or not QUIET:
        print(("PASS " if cond else "FAIL ") + msg)


def primes_upto(limit):
    sieve = bytearray([1]) * (limit + 1)
    sieve[0:2] = b"\x00\x00"
    for p in range(2, isqrt(limit) + 1):
        if sieve[p]:
            sieve[p * p :: p] = bytearray(len(sieve[p * p :: p]))
    return [i for i, v in enumerate(sieve) if v]


def iroot(n, m):
    """floor(n ** (1/m)) for n >= 0, m >= 1, exact big-int Newton."""
    if n < 2:
        return n
    if m == 1:
        return n
    if m == 2:
        return isqrt(n)
    x = 1 << ((n.bit_length() + m - 1) // m)
    while True:
        y = ((m - 1) * x + n // x ** (m - 1)) // m
        if y >= x:
            break
        x = y
    while x ** m > n:
        x -= 1
    while (x + 1) ** m <= n:
        x += 1
    return x


def perfect_power(P):
    """Return (base, prime exponent) if P is a perfect power, else None."""
    if P < 4:
        return None
    for q in primes_upto(P.bit_length()):
        b = iroot(P, q)
        if b >= 2 and b ** q == P:
            return b, q
    return None


def factor(t):
    out = {}
    p = 2
    while p * p <= t:
        while t % p == 0:
            out[p] = out.get(p, 0) + 1
            t //= p
        p += 1 if p == 2 else 2
    if t > 1:
        out[t] = out.get(t, 0) + 1
    return out


def product(n, d, k):
    P = 1
    for i in range(k):
        P *= n + i * d
    return P


def exponent_gcd(n, d, k):
    exps = {}
    for i in range(k):
        for p, e in factor(n + i * d).items():
            exps[p] = exps.get(p, 0) + e
    g = 0
    for e in exps.values():
        g = gcd(g, e)
    return g


def run_box(N, D, KMIN, KMAX):
    hits = []
    for d in range(1, D + 1):
        for n in range(1, N + 1):
            if gcd(n, d) != 1:
                continue
            for k in range(max(2, KMIN), KMAX + 1):
                P = product(n, d, k)
                got = perfect_power(P)
                g = exponent_gcd(n, d, k)
                if (got is not None) != (g >= 2):
                    check(False, f"criteria disagree n={n} d={d} k={k}")
                if got is not None:
                    hits.append((k, d, n, g))
    hits.sort()
    for k, d, n, g in hits:
        print(f"H k={k} n={n} d={d} g={g}")
    print(f"box N={N} D={D} k={KMIN}..{KMAX} hits={len(hits)}")
    return hits


def check_tuple(n, d, k, g):
    P = product(n, d, k)
    true_g = exponent_gcd(n, d, k)
    check(true_g == g, f"tuple n={n} d={d} k={k}: exponent gcd {true_g} == {g}")
    if g >= 2:
        base = 1
        exps = {}
        for i in range(k):
            for p, e in factor(n + i * d).items():
                exps[p] = exps.get(p, 0) + e
        for p, e in exps.items():
            base *= p ** (e // g)
        check(base ** g == P, f"tuple n={n} d={d} k={k}: {base}^{g} == P")
    pp = perfect_power(P)
    check((pp is not None) == (g >= 2),
          f"tuple n={n} d={d} k={k}: big-int criterion agrees ({pp})")


def check_hits(path):
    count = 0
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = dict(kv.split("=") for kv in line.split()[1:])
            k, n, d, g = (int(parts[x]) for x in ("k", "n", "d", "g"))
            check(gcd(n, d) == 1, f"hit n={n} d={d} is primitive")
            check_tuple(n, d, k, g)
            count += 1
    print(f"hits file {path}: {count} entries verified")
    return count


def run_sample(N, D, KMIN, KMAX, count, seed):
    rng = random.Random(seed)
    tested = hits = 0
    while tested < count:
        n = rng.randint(1, N)
        d = rng.randint(1, D)
        if gcd(n, d) != 1:
            continue
        k = rng.randint(KMIN, KMAX)
        tested += 1
        P = product(n, d, k)
        if perfect_power(P) is not None:
            hits += 1
            print(f"HIT k={k} n={n} d={d}")
    print(f"sample N={N} D={D} k={KMIN}..{KMAX} seed={seed}: "
          f"{tested} primitive APs, {hits} perfect powers")
    return hits


def run_counts(outdir, N, D):
    counts = {}
    with open(f"{outdir}/counts_d.txt") as fh:
        for line in fh:
            if line.startswith("#"):
                continue
            parts = dict(kv.split("=") for kv in line.split()[1:])
            d = int(parts["d"])
            counts[d] = (int(parts["phi"]), int(parts["cnt"]))
    total = sum(c for _, c in counts.values())
    # Literal period enumeration for every d <= PERIOD_LIMIT and for a fixed
    # random sample of larger d: count coprime residues in one period and in
    # the remainder, with no use of the recorded phi or of Mobius inversion.
    PERIOD_LIMIT, SAMPLE, SEED = 4096, 64, 672
    ds = sorted(counts)
    rng = random.Random(SEED)
    big = [d for d in ds if d > PERIOD_LIMIT]
    sample = rng.sample(big, min(SAMPLE, len(big)))
    bad = 0
    for d in [d for d in ds if d <= PERIOD_LIMIT] + sample:
        phi, cnt = counts[d]
        period = sum(1 for r in range(1, d + 1) if gcd(r, d) == 1)
        rem = N % d
        lit = (N // d) * period + sum(1 for r in range(1, rem + 1) if gcd(r, d) == 1)
        if period != phi or lit != cnt:
            bad += 1
            check(False, f"counts_d d={d}: recorded (phi={phi},cnt={cnt}) "
                         f"!= literal (phi={period},cnt={lit})")
    check(bad == 0, f"literal period check on {len([d for d in ds if d <= PERIOD_LIMIT]) + len(sample)} "
                    f"of {len(ds)} values of d")
    for d in ds:
        phi, cnt = counts[d]
        if abs(cnt - N * phi / d) >= d:
            check(False, f"counts_d d={d}: cnt {cnt} far from N*phi/d {N*phi/d}")
    with open(f"{outdir}/summary_k.txt") as fh:
        for line in fh:
            if line.startswith("#"):
                continue
            parts = dict(kv.split("=") for kv in line.split()[1:])
            k = int(parts["k"])
            check(int(parts["checked"]) == total,
                  f"summary k={k}: checked == sum_d cnt = {total}")
    print(f"counts verified for D={D}, sum_d cnt = {total}")


def cnt_coprime(N, d):
    """#{1 <= n <= N : gcd(n, d) = 1} by literal period enumeration."""
    if N <= 0:
        return 0
    period = sum(1 for r in range(1, d + 1) if gcd(r, d) == 1)
    rem = N % d
    return (N // d) * period + sum(1 for r in range(1, rem + 1) if gcd(r, d) == 1)


def run_frontier(N, D, K, BOUND):
    """Count primitive APs of length K in the box with largest term >= BOUND."""
    total = above = 0
    for d in range(1, D + 1):
        c = cnt_coprime(N, d)
        total += c
        cut = BOUND - 1 - (K - 1) * d      # count n <= cut separately
        below = cnt_coprime(min(max(cut, 0), N), d)
        above += c - below
    print(f"frontier N={N} D={D} k={K} bound={BOUND}: "
          f"primitive={total} at_or_above_bound={above} below_bound={total - above}")


def main(argv):
    mode = argv[1] if len(argv) > 1 else ""
    if mode == "box" and len(argv) == 6:
        run_box(int(argv[2]), int(argv[3]), int(argv[4]), int(argv[5]))
    elif mode == "tuple" and len(argv) == 6:
        check_tuple(int(argv[2]), int(argv[3]), int(argv[4]), int(argv[5]))
    elif mode == "hits" and len(argv) == 3:
        check_hits(argv[2])
    elif mode == "sample" and len(argv) == 8:
        run_sample(int(argv[2]), int(argv[3]), int(argv[4]), int(argv[5]),
                   int(argv[6]), int(argv[7]))
    elif mode == "counts" and len(argv) == 5:
        run_counts(argv[2], int(argv[3]), int(argv[4]))
    elif mode == "frontier" and len(argv) == 6:
        run_frontier(int(argv[2]), int(argv[3]), int(argv[4]), int(argv[5]))
    else:
        print(__doc__, file=sys.stderr)
        return 64
    print("VERIFY PASS" if FAILS == 0 else f"VERIFY FAIL ({FAILS})")
    return 0 if FAILS == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
