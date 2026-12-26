#!/usr/bin/env python3
"""Independent verification for Erdős #441 package."""
import sys, os, math, re

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "code"))
import erdos441 as E

def main():
    maxN, edges = E.load_pairs()
    ok = True
    # 1. OEIS prefix N=1..1000
    bfile = os.path.join(ROOT, "logs", "sources", "oeis_b068509.txt")
    expected = {}
    with open(bfile) as f:
        for line in f:
            line=line.strip()
            if not line: continue
            n,v=line.split()
            expected[int(n)] = int(v)
    mism=0
    for N in range(1, 1001):
        g = E.g(N, edges)
        if g != expected[N]:
            mism += 1
            if mism <= 10:
                print("MISMATCH bfile", N, g, expected[N])
    print(f"OEIS prefix N=1..1000: mismatches={mism}")
    ok = ok and (mism == 0)

    # 2. jump boundaries
    bad=0
    intervals=[]
    cur=1000; g=34
    mins=[]
    for line in open(os.path.join(ROOT,"results","intervals.csv")):
        if line.startswith("g_N"): continue
        gg,lo,hi=line.strip().split(",")
        intervals.append((int(gg),int(lo),int(hi)))
    # check each interval
    for gg,lo,hi in intervals:
        if E.g(lo, edges) != gg:
            bad+=1
            print("BAD g(N_min)", lo, E.g(lo,edges), gg)
        if E.g(hi, edges) != gg:
            bad+=1
            print("BAD g(N_max)", hi, E.g(hi,edges), gg)
    # check transition g(N_min-1)==gg-1 for gg>34
    for gg,lo,hi in intervals:
        if gg > 34 and lo-1 >= 1:
            if E.g(lo-1, edges) != gg-1:
                bad+=1
                print("BAD transition", lo-1, E.g(lo-1,edges), gg-1)
    print(f"Interval boundaries: bad={bad}")
    ok = ok and (bad == 0)

    # 3. witnesses
    wpath=os.path.join(ROOT,"results","witnesses.txt")
    wbad=0; wcount=0
    lines=open(wpath).read().splitlines()
    i=0
    # map N->g from intervals
    g_of={}
    for gg,lo,hi in intervals:
        for N in range(lo,hi+1):
            g_of[N]=gg
    # also 34 plateau down to 1000
    for N in range(1000,1012):
        g_of[N]=34
    while i < len(lines):
        line=lines[i].strip()
        if not line:
            i+=1; continue
        m=re.match(r"N=(\d+) g=(\d+) size=(\d+)", line)
        if not m:
            i+=1; continue
        N=int(m.group(1)); gclaimed=int(m.group(2)); szclaimed=int(m.group(3))
        i+=1
        nums=list(map(int, lines[i].split()))
        i+=1
        wcount+=1
        if len(nums)!=szclaimed or len(set(nums))!=szclaimed:
            wbad+=1; print("WITNESS size mismatch", N); continue
        if any(x<1 or x>N for x in nums):
            wbad+=1; print("WITNESS out of range", N); continue
        # pairwise lcm
        badpair=False
        for a in range(len(nums)):
            for b in range(a+1,len(nums)):
                if E.lcm(nums[a],nums[b]) > N:
                    badpair=True; break
            if badpair: break
        if badpair:
            wbad+=1; print("WITNESS bad pair", N); continue
        if g_of.get(N) is not None and szclaimed != g_of[N]:
            wbad+=1; print("WITNESS size != g(N)", N, szclaimed, g_of[N]); continue
        if gclaimed != szclaimed:
            wbad+=1; print("WITNESS gclaimed mismatch", N); continue
    print(f"Witnesses: count={wcount} bad={wbad}")
    ok = ok and (wbad == 0) and (wcount == 73)

    # 4. construction comparison sanity
    print("construction_size(10000)=", E.construction_size(10000), "g=", E.g(10000,edges))
    print("ALL OK" if ok else "FAILURES PRESENT")
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
