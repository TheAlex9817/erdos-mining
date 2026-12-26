#!/usr/bin/env python3
"""Independent verifier for Erdos #938 powerful-number 3-term AP census."""
import sys, math, os

def primes_upto(n):
    if n < 2:
        return []
    sieve = bytearray(b"\x01") * (n + 1)
    sieve[0:2] = b"\x00\x00"
    i = 2
    while i * i <= n:
        if sieve[i]:
            for j in range(i * i, n + 1, i):
                sieve[j] = 0
        i += 1
    return [i for i in range(2, n + 1) if sieve[i]]

def powerful_up_to(X):
    # Independent recursive enumeration: primes strictly increasing, exponent >= 2.
    limit = int(math.isqrt(X)) + 2
    ps = [p for p in primes_upto(limit) if p * p <= X]
    out = set()

    def rec(idx, cur):
        out.add(cur)
        for j in range(idx, len(ps)):
            p = ps[j]
            if p * p > X // cur:
                break
            pe = p * p
            while pe <= X // cur:
                rec(j + 1, cur * pe)
                if pe > X // (p * cur):
                    break
                pe *= p

    rec(0, 1)
    return sorted(out)

def is_powerful(n):
    # direct factorization check
    if n <= 0:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            cnt = 0
            while n % d == 0:
                n //= d
                cnt += 1
            if cnt < 2:
                return False
        d += 1 if d == 2 else 2
    if n > 1:
        # remaining prime exponent 1 -> not powerful
        return False
    return True

def main():
    X = int(sys.argv[1]) if len(sys.argv) > 1 else 1000000000000
    result_path = sys.argv[2] if len(sys.argv) > 2 else None

    nums = powerful_up_to(X)
    idx = {v: i for i, v in enumerate(nums)}

    # recompute APs
    recomputed = []
    for k in range(len(nums) - 2):
        a, b, c = nums[k], nums[k + 1], nums[k + 2]
        if 2 * b == a + c:
            recomputed.append((a, b, c))

    # read claimed
    claimed = []
    if result_path and os.path.exists(result_path):
        with open(result_path) as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = line.split()
                claimed.append((int(parts[0]), int(parts[1]), int(parts[2])))

    ok = True
    errors = []

    # count check
    print(f"X={X} powerful_count={len(nums)} recomputed_ap_count={len(recomputed)}")

    # claimed == recomputed
    if sorted(claimed) != sorted(recomputed):
        ok = False
        errors.append(f"claimed set differs from recomputed: claimed={claimed} recomputed={recomputed}")

    # verify each recomputed triple
    for a, b, c in recomputed:
        if not (a < b < c):
            errors.append(f"not ordered: {a} {b} {c}"); ok = False
        if 2 * b != a + c:
            errors.append(f"not AP: {a} {b} {c}"); ok = False
        if a not in idx or b not in idx or c not in idx:
            errors.append(f"not in powerful list: {a} {b} {c}"); ok = False
            continue
        ia, ib, ic = idx[a], idx[b], idx[c]
        if not (ib == ia + 1 and ic == ia + 2):
            errors.append(f"not consecutive: {a} {b} {c}"); ok = False
        for n in (a, b, c):
            if not is_powerful(n):
                errors.append(f"not powerful by factorization: {n}"); ok = False

    # cross-check enumeration method for small X
    if X <= 1000000:
        # a^2 b^3 method
        alt = set()
        b = 1
        while b ** 3 <= X:
            bb = b ** 3
            a = 1
            while a * a * bb <= X:
                alt.add(a * a * bb)
                a += 1
            b += 1
        if sorted(alt) != nums:
            errors.append("cross-check a^2 b^3 enumeration mismatch"); ok = False
        else:
            print("cross-check a^2 b^3: OK")

    if claimed:
        print("first AP:", claimed[0] if claimed else None)
    print("APs:")
    for t in recomputed:
        print(" ", t)

    if errors:
        for e in errors:
            print("ERROR:", e)
        sys.exit(1)
    print("VERIFICATION: PASS")
    sys.exit(0)

if __name__ == "__main__":
    main()
