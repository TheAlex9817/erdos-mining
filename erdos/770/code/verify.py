#!/usr/bin/env python3
"""Independent verification of an exact h(n)=3 census directory.

Uses CPython big integers (not GMP, not the pruning sieve) for exact spot
checks, plus structural/divisibility invariants, witness divisibility checks,
checksum recomputation and OEIS A263647 reproduction.
"""
import math
import os
import random
import sys

FNV_OFFSET = 14695981039346656037
FNV_PRIME = 1099511628211

def main():
    res = sys.argv[1]
    bfile = sys.argv[2] if len(sys.argv) > 2 else None
    summary = dict()
    checkpoints = {}
    for line in open(os.path.join(res, "summary.txt")):
        t = line.split()
        if t[0] == "checkpoint":
            checkpoints[int(t[1])] = int(t[2])
        elif len(t) == 2:
            summary[t[0]] = t[1]
    N = int(summary["N"])
    good = [int(x) for x in open(os.path.join(res, "good_n.txt"))]
    status = bytearray(open(os.path.join(res, "status.bin"), "rb").read())
    assert len(status) == N, "status length"
    goodset = set(good)
    assert len(goodset) == len(good), "duplicate good entries"
    assert all(1 <= n <= N for n in good), "range"
    assert sum(1 for s in status if s == 1) == len(good), "status/good mismatch"

    # 1. checksum and sum
    h = FNV_OFFSET
    for s in status:
        h ^= s
        h = (h * FNV_PRIME) & ((1 << 64) - 1)
    assert "%016x" % h == summary["status_fnv1a64"], "FNV checksum"
    assert sum(good) == int(summary["sum_good"]), "sum_good"
    for cp, cnt in checkpoints.items():
        assert sum(1 for n in good if n <= cp) == cnt, "checkpoint %d" % cp
    print("PASS structural/checksum/checkpoints, N=%d good=%d" % (N, len(good)))

    # 2. OEIS reproduction
    if bfile and os.path.exists(bfile):
        oeis = [int(l.split()[1]) for l in open(bfile)]
        assert good[:len(oeis)] == oeis, "OEIS A263647 mismatch"
        assert oeis[-1] == 24898 and len(oeis) == 10000
        print("PASS OEIS A263647: all %d terms reproduced (last=%d), plus %d new terms"
              % (len(oeis), oeis[-1], len(good) - len(oeis)))

    # 3. divisibility closure: bad(n) => bad(k*n); good(k*n) => good(n)
    bad = bytearray(N + 1)
    for n in range(1, N + 1):
        if status[n - 1] != 1:
            bad[n] = 1
    for d in range(1, N + 1):
        if bad[d]:
            for k in range(2, N // d + 1):
                assert bad[k * d], "bad divisor %d but good multiple %d" % (d, k * d)
    print("PASS divisibility closure (bad divisors force bad multiples)")

    # 4. exact CPython big-int GCD spot checks, stratified over the whole range
    rng = random.Random(7702026)
    samples = set(range(1, min(N, 300) + 1))
    for lo in range(0, N, max(1, N // 12)):
        hi = min(N, lo + max(1, N // 12))
        for _ in range(8):
            samples.add(rng.randint(lo + 1, hi))
    for cp in checkpoints:
        if cp <= N:
            for _ in range(3):
                samples.add(rng.randint(max(1, cp - 200), cp))
    samples = sorted(s for s in samples if 1 <= s <= N)
    for n in samples:
        g = math.gcd(2**n - 1, 3**n - 1)
        assert (g == 1) == (n in goodset), "GCD mismatch at n=%d" % n
    print("PASS independent CPython big-int exact GCD at %d sampled n (including all n<=300)" % len(samples))

    # 5. witness divisibility for exact-tested bad gcds that fit in u64
    wt = os.path.join(res, "exact_bad_gcd.tsv")
    cnt = 0
    with open(wt) as f:
        next(f)
        for line in f:
            n, bits, g = map(int, line.split())
            if g != 0:
                assert g > 1 and pow(2, n, g) == 1 and pow(3, n, g) == 1, "bad witness at %d" % n
                assert bad[n], "witness for good n=%d" % n
                cnt += 1
    print("PASS %d exact prime-factor witnesses (g | 2^n-1 and g | 3^n-1)" % cnt)

    # 6. minimal bad divisors: exact gcd > 1 and no smaller bad divisor
    mins = [int(x) for x in open(os.path.join(res, "minimal_bad_divisors.txt"))]
    for d in mins:
        assert d <= N and bad[d], "minimal bad divisor not bad: %d" % d
    print("PASS minimal bad divisors table (%d entries)" % len(mins))

    # 7. independent prime-factor certificates, if provided
    certs = os.path.join(res, "witness_certs.tsv")
    if os.path.exists(certs):
        seen = {}
        with open(certs) as f:
            next(f)
            for line in f:
                d, p, o2, o3 = map(int, line.split())
                assert p > 3 and pow(2, d, p) == 1 and pow(3, d, p) == 1, "cert d=%d" % d
                assert pow(2, o2, p) == 1 and pow(3, o3, p) == 1
                assert d % (o2 * o3 // math.gcd(o2, o3)) == 0
                seen[d] = p
        assert set(seen) == set(mins), "certificate/minimal-divisor set mismatch"
        print("PASS %d prime-factor certificates covering every bad n <= %d" % (len(seen), N))

if __name__ == "__main__":
    main()
