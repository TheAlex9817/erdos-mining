#!/usr/bin/env python3
"""Independent verification for Erdos #10 / OEIS A387053 extension to 1e8.

Primality is checked by deterministic Miller-Rabin for 32-bit integers,
independent of the sieve used by code/compute_a.c.
"""
import gzip, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PACKED = os.path.join(ROOT, "results", "a387053_n2_to_100000000.packed")
BFILE = os.path.join(HERE, "b387053.txt")
OLD_TABLE = os.path.join(os.path.dirname(ROOT), "10", "results", "a387053_n2_to_10000000.txt.gz")
N = 100000000

def decode_value(data, n):
    return (data[n // 4] >> ((n % 4) * 2)) & 3

def is_prime_mr(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d = n - 1
    s = 0
    while d % 2 == 0:
        s += 1
        d //= 2
    for a in (2, 7, 61):
        if a % n == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True

def mr_a(n):
    if n >= 2 and is_prime_mr(n):
        return 0
    exps = [e for e in range(0, 27) if (1 << e) <= n]
    for e in exps:
        r = n - (1 << e)
        if r >= 2 and is_prime_mr(r):
            return 1
    for i in range(len(exps)):
        for j in range(i + 1, len(exps)):
            r = n - (1 << exps[i]) - (1 << exps[j])
            if r >= 2 and is_prime_mr(r):
                return 2
    for i in range(len(exps)):
        for j in range(i + 1, len(exps)):
            for k in range(j + 1, len(exps)):
                r = n - (1 << exps[i]) - (1 << exps[j]) - (1 << exps[k])
                if r >= 2 and is_prime_mr(r):
                    return 3
    return 4

def main():
    with open(PACKED, "rb") as f:
        data = f.read()

    counts = [0, 0, 0, 0, 0]
    maxval = -1
    maxn = None
    first3_new = None
    a3_first = []
    a3_last = []
    a3_reservoir = []
    rng = random.Random(20261225)
    total_a3_new = 0

    for b in range(len(data)):
        byte = data[b]
        base = b * 4
        for slot in range(4):
            n = base + slot
            if n < 2 or n > N:
                continue
            v = (byte >> (slot * 2)) & 3
            if v < len(counts):
                counts[v] += 1
            if v > maxval:
                maxval = v
                maxn = n
            if v == 3 and n > 10000000:
                total_a3_new += 1
                if first3_new is None:
                    first3_new = n
                if len(a3_first) < 20:
                    a3_first.append(n)
                a3_last.append(n)
                if len(a3_last) > 20:
                    a3_last.pop(0)
                # reservoir sample of 200
                if len(a3_reservoir) < 200:
                    a3_reservoir.append(n)
                else:
                    j = rng.randrange(total_a3_new)
                    if j < 200:
                        a3_reservoir[j] = n

    print("packed counts (n=2..1e8):", {k: counts[k] for k in range(5)})
    print("packed max:", maxval, "at", maxn)
    print("packed values >=4:", counts[4] if len(counts) > 4 else 0)
    print("first a=3 in new range:", first3_new)
    print("num a=3 in new range:", total_a3_new)

    # prefix vs OEIS b-file
    mism_b = 0
    with open(BFILE) as f:
        for line in f:
            parts = line.split()
            if len(parts) != 2:
                continue
            nn, vv = int(parts[0]), int(parts[1])
            if 2 <= nn <= 10001:
                if decode_value(data, nn) != vv:
                    mism_b += 1
                    if mism_b <= 10:
                        print("BFILE MISMATCH", nn, decode_value(data, nn), vv)
    print("prefix vs OEIS b-file mismatches:", mism_b)

    # prefix vs old table
    mism_old = 0
    with gzip.open(OLD_TABLE, "rt") as f:
        for line in f:
            parts = line.split()
            if len(parts) != 2:
                continue
            nn, vv = int(parts[0]), int(parts[1])
            if 2 <= nn <= 10000000:
                if decode_value(data, nn) != vv:
                    mism_old += 1
                    if mism_old <= 10:
                        print("OLD TABLE MISMATCH", nn, decode_value(data, nn), vv)
    print("prefix vs old 10M table mismatches:", mism_old)

    # independent sample verification
    random.seed(20261225)
    sample = set()
    sample.update(range(2, 102))
    sample.update(range(10000000 - 5, 10000000 + 6))
    sample.update(range(10000001, 10000101))
    sample.update(range(N - 99, N + 1))
    for _ in range(250):
        sample.add(random.randint(2, N))
    sample.update(a3_first)
    sample.update(a3_last)
    sample.update(a3_reservoir)
    sample = sorted(x for x in sample if 2 <= x <= N)
    print("sample size:", len(sample))
    bad = 0
    for n in sample:
        d = mr_a(n)
        t = decode_value(data, n)
        if d != t:
            bad += 1
            if bad <= 20:
                print("SAMPLE DIFF", n, "packed", t, "mr", d)
    print("sample verification failures:", bad)
    if mism_b != 0 or mism_old != 0 or bad != 0:
        sys.exit(1)
    print("ALL CHECKS PASSED")

if __name__ == "__main__":
    main()
