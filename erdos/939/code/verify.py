#!/usr/bin/env python3
"""Independent verification of the 3-powerful triple census."""
import math, os, sys

def factor(n):
    f = {}
    d = 2
    while d * d <= n:
        while n % d == 0:
            f[d] = f.get(d, 0) + 1
            n //= d
        d += 1 if d == 2 else 2
    if n > 1:
        f[n] = f.get(n, 0) + 1
    return f

def is_3pow(n):
    if n == 1:
        return True
    return all(e >= 3 for e in factor(n).values())

def check_file(path):
    nlines = 0
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            parts = line.split()
            if len(parts) != 3:
                print("BAD LINE", path, line); return False
            a, b, c = map(int, parts)
            if a + b != c:
                print("SUM FAIL", path, a, b, c); return False
            if math.gcd(a, b) != 1:
                print("GCD FAIL", path, a, b); return False
            for x in (a, b, c):
                if not is_3pow(x):
                    print("NOT 3POW", path, x, factor(x)); return False
            nlines += 1
    print(path, "OK lines=", nlines)
    return True

def main():
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    resdir = os.path.join(base, "results")
    ok = True
    for X in ["1e9", "1e10", "1e11", "1e12"]:
        p = os.path.join(resdir, "triples_%s.txt" % X)
        if not os.path.exists(p):
            print("MISSING", p); ok = False; continue
        if not check_file(p):
            ok = False
    # independent small re-enumeration up to 1e7 expecting 0
    sys.path.insert(0, os.path.join(base, "code"))
    # inline small enumeration
    def primes_upto(n):
        sieve = bytearray([1]) * (n + 1)
        sieve[0:2] = b"\x00\x00"
        i = 2
        while i * i <= n:
            if sieve[i]:
                for j in range(i * i, n + 1, i):
                    sieve[j] = 0
            i += 1
        return [i for i in range(2, n + 1) if sieve[i]]
    def gen3pow(X):
        L = int(round(X ** (1.0 / 3.0))) + 2
        while (L + 1) ** 3 <= X:
            L += 1
        while L ** 3 > X:
            L -= 1
        primes = primes_upto(L)
        res = set()
        def rec(idx, cur):
            if cur > X:
                return
            res.add(cur)
            for j in range(idx, len(primes)):
                p = primes[j]
                pe = p ** 3
                if cur * pe > X:
                    break
                val = cur * pe
                while val <= X:
                    rec(j + 1, val)
                    if val > X // p:
                        break
                    val *= p
        rec(0, 1)
        return sorted(res)
    nums = gen3pow(10 ** 7)
    S = set(nums)
    cnt = 0
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            s = nums[i] + nums[j]
            if s > 10 ** 7:
                break
            if s in S and math.gcd(nums[i], nums[j]) == 1:
                cnt += 1
    print("independent re-enumeration up to 1e7: triples=", cnt, "(expected 0)")
    if cnt != 0:
        ok = False
    print("ALL OK" if ok else "FAILURES")
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
