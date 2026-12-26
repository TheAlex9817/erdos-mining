#!/usr/bin/env python3
import sys, time

def isprime(n):
    if n<2: return False
    if n<4: return True
    if n%2==0: return False
    i=3
    while i*i<=n:
        if n%i==0: return False
        i+=2
    return True

def solve(n, time_limit=300):
    ps = [p for p in range(2, n+1) if isprime(p)]
    k = len(ps)
    maxhit = [(n + p - 1)//p for p in ps]
    cover = []
    for pi, p in enumerate(ps):
        c = [[] for _ in range(p)]
        for m in range(1, n+1):
            c[m % p].append(m)
        cover.append(c)
    hits = [0]*(n+1)
    assigned = {}
    start = time.time()
    suffix_cap = [0]*(k+1)
    for i in range(k-1, -1, -1):
        suffix_cap[i] = suffix_cap[i+1] + maxhit[i]
    sys.setrecursionlimit(100000)
    Ms = list(range(1, n+1))
    nodes=[0]
    depth=[0]
    maxdepth=[0]
    def backtrack(i):
        nodes[0]+=1
        depth[0]+=1
        if depth[0]>maxdepth[0]: maxdepth[0]=depth[0]
        if time.time() - start > time_limit:
            return 'TIMEOUT'
        if i == k:
            for m in Ms:
                if hits[m] < 2:
                    return None
            return {ps[pi]: assigned[ps[pi]] for pi in range(k)}
        p = ps[i]
        rem_after = k - i - 1
        for r in range(p):
            newly = cover[i][r]
            for m in newly:
                hits[m] += 1
            assigned[p] = r
            ok = True
            total_def = 0
            for m in Ms:
                d = 2 - hits[m]
                if d > rem_after:
                    ok = False
                    break
                if d > 0:
                    total_def += d
            if ok and total_def > suffix_cap[i+1]:
                ok = False
            if ok:
                res = backtrack(i+1)
                if res not in (None, 'TIMEOUT'):
                    return res
                if res == 'TIMEOUT':
                    return 'TIMEOUT'
            depth[0]-=1
            del assigned[p]
            for m in newly:
                hits[m] -= 1
        return None
    res = backtrack(0)
    print("NODES", nodes[0], "MAXDEPTH", maxdepth[0], file=sys.stderr)
    return res, ps

if __name__ == "__main__":
    n = int(sys.argv[1])
    tl = int(sys.argv[2]) if len(sys.argv)>2 else 300
    res, ps = solve(n, tl)
    if res == 'TIMEOUT':
        print("TIMEOUT")
    elif res is None:
        print("NO SOLUTION")
    else:
        print("SOLUTION:")
        for p in ps:
            print(f"  a_{p} = {res[p]}")
        for m in range(1, n+1):
            cnt = sum(1 for p in ps if m % p == res[p])
            assert cnt >= 2, f"m={m} has {cnt}"
        print("VERIFIED all m have >=2")
    print("primes:", ps)
    print("num primes:", len(ps))
