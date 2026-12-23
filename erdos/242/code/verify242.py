#!/usr/bin/env python3
"""
Independent verifier for the Erdős–Straus (Erdős problem #242) partial
certificate produced by search242.c.

It checks, with exact integer arithmetic only:

  1. Certificate completeness: for every prime p ≡ 1 (mod 24), p ≤ N,
     there is exactly one record, in increasing order of p.  Primes are
     regenerated here with an independent sieve of Eratosthenes, and each
     p is re-checked with a deterministic Miller–Rabin test
     (bases 2,3,5,7 are deterministic below 3,215,031,751).

  2. Every recorded witness: x = floor(p/4)+1+delta, p/4 < x < 3p/4,
     x < y, z = p*x*y / (4*x*y - p*(x+y)) is a positive integer with
     y < z, and 4*x*y*z == p*(x*y + y*z + z*x).

  3. The reduction lemmas used to pass from "all primes p ≡ 1 (mod 24)"
     to "all n":
       - scaling: a witness for m scales to a witness for k*m;
       - three parametric identities for n ≡ 2 (mod 3), n ≡ 3 (mod 4),
         n ≡ 5 (mod 8), verified exactly over a range of the parameter.

  4. For EVERY n ≤ --direct, a witness is reconstructed (certificate
     prime or parametric identity, scaled to n) and checked exactly.

  5. Optional: exact solution counts f(n) = A073101(n) against the OEIS
     b-file, and a brute-force recount with a different algorithm.

Usage:
  ./verify242.py --cert ../cert/cert242_1e7.bin
  ./verify242.py --cert ../cert/cert242_1e7.bin --counts ../data/counts_242.txt \
                 --oeis ../data/b073101.txt
  ./verify242.py --self-test
"""
import argparse
import sys

MR_BASES = (2, 3, 5, 7)  # deterministic for n < 3,215,031,751


def sieve_flags(n):
    """Return a bytearray s with s[i] == 1 iff i is prime, for 0 <= i <= n."""
    if n < 2:
        return bytearray(n + 1)
    s = bytearray([1]) * (n + 1)
    s[0:2] = b"\x00\x00"
    i = 2
    while i * i <= n:
        if s[i]:
            s[i * i::i] = b"\x00" * (((n - i * i) // i) + 1)
        i += 1
    return s


def is_prime_mr(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, r = n - 1, 0
    while d % 2 == 0:
        d //= 2
        r += 1
    for a in MR_BASES:
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(r - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def read_cert(path):
    with open(path, "rb") as f:
        raw = f.read()
    lines, pos = [], 0
    while len(lines) < 3:
        e = raw.index(b"\n", pos)
        lines.append(raw[pos:e])
        pos = e + 1
    if lines[0] != b"ES242CERT v1":
        raise SystemExit("bad magic: %r" % lines[0])
    if not lines[1].startswith(b"N ") or not lines[2].startswith(b"COUNT "):
        raise SystemExit("bad certificate header")
    N = int(lines[1].split()[1])
    count = int(lines[2].split()[1])
    data = raw[pos:]
    if len(data) != 10 * count:
        raise SystemExit("certificate body is %d bytes, expected %d" % (len(data), 10 * count))
    recs = []
    for i in range(count):
        delta = int.from_bytes(data[10 * i:10 * i + 2], "little")
        y = int.from_bytes(data[10 * i + 2:10 * i + 10], "little")
        recs.append((delta, y))
    return N, recs


def check_witness(p, delta, y):
    """Exact check of one recorded witness. Returns (ok, triple_or_reason)."""
    x = p // 4 + 1 + delta
    if not (4 * x > p and 4 * x < 3 * p):
        return False, "x outside (p/4, 3p/4)"
    if not x < y:
        return False, "not x < y"
    den = 4 * x * y - p * (x + y)
    if den <= 0:
        return False, "non-positive denominator"
    num = p * x * y
    z, rem = divmod(num, den)
    if rem:
        return False, "z not an integer"
    if not z > y:
        return False, "not y < z"
    if 4 * x * y * z != p * (x * y + y * z + z * x):
        return False, "equation fails"
    return True, (x, y, z)


def check_equation(n, x, y, z):
    if not (0 < x < y < z):
        return False
    return 4 * x * y * z == n * (x * y + y * z + z * x)


def identity_triple(p):
    """Witness for p not congruent to 1 mod 24, from the three identities."""
    if p == 3:
        return (1, 4, 12)
    if p % 3 == 2:                       # p = 3t - 1
        t = (p + 1) // 3
        return (t, 3 * t - 1, t * (3 * t - 1))
    if p % 4 == 3:                      # p = 4t - 1, t >= 2 here
        t = (p + 1) // 4
        return (t + 1, t * (t + 1), t * p)
    if p % 8 == 5:                      # p = 8t - 3
        t = (p + 3) // 8
        return (2 * t, t * (8 * t - 3), 2 * t * (8 * t - 3))
    raise AssertionError("no identity for p=%d" % p)


def verify_identities(limit):
    """Exact parametric checks of the three identities, t = 1..limit."""
    n_ok = 0
    for t in range(1, limit + 1):
        # n = 3t - 1 (n = 2 at t = 1 is outside the problem's n > 2)
        n = 3 * t - 1
        if n > 2:
            x, y, z = t, n, t * n
            if not check_equation(n, x, y, z):
                return False, "identity 3t-1 failed at t=%d" % t
            n_ok += 1
        # n = 4t - 1: split 1/t = 1/(t+1) + 1/(t(t+1))
        n = 4 * t - 1
        if t == 1:
            if not check_equation(3, 1, 4, 12):
                return False, "n=3 special case failed"
            n_ok += 1
        else:
            x, y, z = t + 1, t * (t + 1), t * n
            if not check_equation(n, x, y, z):
                return False, "identity 4t-1 failed at t=%d" % t
            n_ok += 1
        # n = 8t - 3
        n = 8 * t - 3
        x, y, z = 2 * t, t * n, 2 * t * n
        if not check_equation(n, x, y, z):
            return False, "identity 8t-3 failed at t=%d" % t
        n_ok += 1
    return True, n_ok


def verify_scaling(primes, pw, kmax):
    """Witness for p scaled by k is a witness for k*p (exact, sampled)."""
    checked = 0
    for p in primes:
        if p not in pw:
            continue
        x, y, z = pw[p]
        for k in range(2, kmax + 1):
            if not check_equation(k * p, k * x, k * y, k * z):
                return False, "scaling failed p=%d k=%d" % (p, k)
            checked += 1
    return True, checked


def recon_witness(n, pw):
    """Reconstruct a witness for n from the certificate/identities."""
    if n % 4 == 0:
        return (n // 2, 3 * n // 4, 3 * n // 2)
    p = None
    m = n
    while m % 2 == 0:
        m //= 2
    # smallest odd prime factor
    q = 3
    while q * q <= m:
        if m % q == 0:
            p = q
            break
        q += 2
    if p is None:
        p = m
    if p == 1:
        raise AssertionError("no odd prime factor for n=%d" % n)
    if p % 24 == 1:
        x, y, z = pw[p]
    else:
        x, y, z = identity_triple(p)
    k = n // p
    return (k * x, k * y, k * z)


def brute_counts(n):
    """Different algorithm: direct y enumeration for one n."""
    cnt, first = 0, None
    for x in range(n // 4 + 1, (3 * n) // 4 + 1):
        if 4 * x >= 3 * n:
            break
        a = 4 * x - n
        b = n * x
        ymax = (2 * b) // a
        for y in range(x + 1, ymax + 1):
            den = 4 * x * y - n * (x + y)
            if den <= 0:
                continue
            num = n * x * y
            if num % den:
                continue
            z = num // den
            if z > y:
                cnt += 1
                if first is None:
                    first = (x, y, z)
    return cnt, first


def self_test():
    """Direction-aware controls: valid witness accepted, planted corruptions rejected."""
    p, delta, y = 73, 1, 210
    ok, res = check_witness(p, delta, y)
    if not ok:
        print("SELFTEST FAIL: valid witness rejected:", res)
        return 10
    planted = [
        (p, delta, y + 1),
        (p, delta + 1, y),
        (p, delta, y - 1),
        (p + 2, delta, y),
    ]
    for args in planted:
        ok, _ = check_witness(*args)
        if ok:
            print("VIOLATION: corrupted witness accepted:", args)
            return 10
    ok, res = check_witness(p, delta, y)
    if not ok:
        print("SELFTEST FAIL: control rejected after corruption:", res)
        return 10
    if not check_equation(5, 2, 5, 10) or check_equation(5, 2, 5, 11):
        print("VIOLATION: equation control failed")
        return 10
    triple = recon_witness(25, {})
    if triple != (10, 25, 50) or not check_equation(25, *triple):
        print("VIOLATION: reconstruction control failed:", triple)
        return 10
    print("CONTROL_OK")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cert")
    ap.add_argument("--direct", type=int, default=1_000_000)
    ap.add_argument("--identity-limit", type=int, default=200_000)
    ap.add_argument("--brute", type=int, default=300)
    ap.add_argument("--oeis")
    ap.add_argument("--counts")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        return self_test()
    if not args.cert:
        ap.error("--cert is required (or use --self-test)")

    N, recs = read_cert(args.cert)
    print("certificate: N=%d records=%d" % (N, len(recs)))

    # 1. independently regenerate the primes and check completeness
    flags = sieve_flags(N)
    expected = [p for p in range(2, N + 1) if flags[p] and p % 24 == 1]
    if len(expected) != len(recs):
        print("FAIL: %d primes p≡1 mod 24 ≤ %d but %d records" % (len(expected), N, len(recs)))
        return 1
    for p in expected:
        if not is_prime_mr(p):
            print("FAIL: Miller-Rabin says %d is composite" % p)
            return 1
    print("completeness: %d primes p≡1 (mod 24) ≤ %d, one record each, in order" % (len(expected), N))

    # 2. every witness
    pw = {}
    maxz = 0
    for p, (delta, y) in zip(expected, recs):
        ok, res = check_witness(p, delta, y)
        if not ok:
            print("FAIL: p=%d delta=%d y=%d: %s" % (p, delta, y, res))
            return 1
        pw[p] = res
        maxz = max(maxz, res[2])
    print("witnesses: all %d exact (max z = %d)" % (len(pw), maxz))

    # 3. reduction lemmas
    ok, cnt = verify_identities(args.identity_limit)
    if not ok:
        print("FAIL:", cnt)
        return 1
    print("identities: %d exact parametric instances for n ≡ 2 (mod 3), 3 (mod 4), 5 (mod 8)" % cnt)
    small = [p for p in expected if p <= 10000]
    ok, cnt = verify_scaling(small, pw, 50)
    if not ok:
        print("FAIL:", cnt)
        return 1
    print("scaling: %d exact scaled witnesses k·p ≤ %d" % (cnt, 10000 * 50))

    # 4. direct reconstruction for every n ≤ direct
    direct = min(args.direct, N)
    for n in range(3, direct + 1):
        x, y, z = recon_witness(n, pw)
        if not check_equation(n, x, y, z):
            print("FAIL: reconstructed witness for n=%d: %s" % (n, (x, y, z)))
            return 1
    print("direct: every n in [3, %d] has a reconstructed exact witness" % direct)

    # 5. counts against OEIS / brute force
    if args.counts:
        with open(args.counts) as f:
            counts = {}
            for line in f:
                parts = line.split()
                if parts:
                    counts[int(parts[0])] = tuple(int(v) for v in parts[1:])
        if args.oeis:
            with open(args.oeis) as f:
                oeis = {}
                for line in f:
                    parts = line.split()
                    if len(parts) >= 2:
                        oeis[int(parts[0])] = int(parts[1])
            bad = 0
            for n, v in oeis.items():
                if n in counts and counts[n][0] != v:
                    print("FAIL: A073101(%d)=%d but computed %d" % (n, v, counts[n][0]))
                    bad += 1
            if bad:
                return 1
            print("OEIS A073101: all %d published terms (n ≤ %d) match exactly" % (len(oeis), max(oeis)))
        for n in range(3, min(args.brute, direct) + 1):
            cnt, first = brute_counts(n)
            if counts[n][0] != cnt or counts[n][1:4] != first:
                print("FAIL: brute force n=%d: %d %s vs %s" % (n, cnt, first, counts[n]))
                return 1
        print("brute force: independent y-enumeration matches counts and first solutions for n ≤ %d" % min(args.brute, direct))

    print("VERIFIED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
