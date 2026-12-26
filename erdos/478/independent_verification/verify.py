#!/usr/bin/env python3
"""Independent verification for Erdos #478 census (|{k! mod p}|, k=1..p-1)."""
import sys, os, math, random

def is_prime(n):
    if n < 2: return False
    if n % 2 == 0: return n == 2
    d = n - 1; r = 0
    while d % 2 == 0: d //= 2; r += 1
    for a in (2,3,5,7,11,13,17,19,23,29,31,37):
        if a % n == 0: continue
        x = pow(a, d, n)
        if x == 1 or x == n-1: continue
        for _ in range(r-1):
            x = x*x % n
            if x == n-1: break
        else:
            return False
    return True

def count_direct(p):
    seen = set()
    f = 1
    for k in range(1, p):
        f = (f * k) % p
        seen.add(f)
    return len(seen)

def sieve_primes(limit):
    if limit < 2: return []
    sieve = bytearray(b'\x01') * (limit+1)
    sieve[0:2] = b'\x00\x00'
    for i in range(2, int(limit**0.5)+1):
        if sieve[i]:
            step = i
            start = i*i
            sieve[start:limit+1:step] = b'\x00' * (((limit - start)//step)+1)
    return [i for i in range(2, limit+1) if sieve[i]]

def main():
    census_path = sys.argv[1] if len(sys.argv) > 1 else "results/census_p_le_2e6.txt"
    oeis_path = sys.argv[2] if len(sys.argv) > 2 else "logs/oeis_b210184.txt"
    # load census
    rows = []
    with open(census_path) as fh:
        for line in fh:
            line=line.strip()
            if not line or line.startswith("#"): continue
            parts = line.split()
            if len(parts) != 2: 
                print("BAD LINE:", line); sys.exit(1)
            p, c = int(parts[0]), int(parts[1])
            rows.append((p,c))
    print(f"Loaded {len(rows)} rows from {census_path}")
    # sorted unique
    ps = [r[0] for r in rows]
    assert ps == sorted(ps), "not sorted"
    assert len(set(ps)) == len(ps), "duplicate primes"
    # all primes
    bad = [p for p,c in rows if not is_prime(p)]
    assert not bad, f"non-prime entries: {bad[:10]}"
    # range check
    for p,c in rows:
        assert 1 <= c <= p-1, f"count out of range at p={p}: {c}"
    N = ps[-1]
    print(f"Range: {ps[0]} .. {N}; primes={len(rows)}")
    # completeness vs sieve
    primes = sieve_primes(N)
    assert primes == ps, f"prime list mismatch (expected {len(primes)}, got {len(ps)})"
    print(f"Completeness: all {len(primes)} primes <= {N} present (OK)")
    # OEIS prefix check
    if os.path.exists(oeis_path):
        oeis = {}
        with open(oeis_path) as fh:
            for line in fh:
                line=line.strip()
                if not line: continue
                a,b = line.split()
                oeis[int(a)] = int(b)
        # first 10000 primes correspond to indices 1..10000; oeis keys are indices not primes.
        # Build map index->prime? We only have our primes list; compare first 10000 of our primes? 
        # OEIS b-file: n a(n) for n=1..10000 where p = nth prime. Our census is keyed by p.
        # We can't directly map without nth prime; but our primes list IS nth primes. So for i in 0..9999, p=primes[i], expected count = oeis[i+1]-1.
        mism = 0
        for i in range(min(10000, len(primes))):
            p = primes[i]
            exp = oeis.get(i+1)
            if exp is None: break
            got = dict(rows)[p]
            if got != exp - 1:
                mism += 1
                if mism <= 5: print(f"MISMATCH idx={i+1} p={p} got={got} oeis-1={exp-1}")
        print(f"OEIS prefix check: compared {min(10000,len(primes))} primes; mismatches={mism}")
        assert mism == 0, "OEIS prefix mismatch"
    else:
        print(f"OEIS file not found at {oeis_path}; skipping prefix check")
    # Sample direct recompute
    sample = []
    # first few
    sample += [2,3,5,7,11,13,97,1009]
    # every 1000th prime
    for i in range(0, len(primes), 1000):
        sample.append(primes[i])
    # last 20
    sample += primes[-20:]
    sample = sorted(set(x for x in sample if x <= N))
    d = dict(rows)
    bads = 0
    for p in sample:
        got = d[p]
        exp = count_direct(p)
        if got != exp:
            bads += 1
            print(f"SAMPLE MISMATCH p={p} census={got} direct={exp}")
    print(f"Sample direct recompute: {len(sample)} primes; mismatches={bads}")
    assert bads == 0
    # summary
    import statistics
    ratios = [c/p for p,c in rows]
    print(f"Mean |A_p|/p = {sum(c for _,c in rows)/sum(p for p,_ in rows):.6f}")
    print(f"Mean per-prime ratio = {statistics.mean(ratios):.6f}")
    print(f"1-1/e = {1-1/math.e:.6f}")
    print("ALL CHECKS PASSED")

if __name__ == "__main__":
    main()
