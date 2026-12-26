#!/usr/bin/env python3
"""Independent verification for Erdos #1095 package."""
import json, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import erdos_ref as ref

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BFILE = os.path.join(BASE, "logs", "sources", "oeis_b003458.txt")
SCANLOG = os.path.join(BASE, "logs", "scan", "run.log")

def main():
    ok = True
    # 1. published prefix
    terms = []
    with open(BFILE) as f:
        for line in f:
            line=line.strip()
            if not line or line.startswith("#"): continue
            parts=line.split()
            if len(parts)!=2: continue
            terms.append((int(parts[0]), int(parts[1])))
    print(f"published terms: {len(terms)}")
    # verify all good
    bad=[]
    for k,n in terms:
        if not ref.is_good(n,k):
            bad.append((k,n))
    print(f"terms failing is_good: {len(bad)}")
    if bad: ok=False; print("BAD", bad[:5])
    # minimality for first 8 (small)
    for k,n in terms[:8]:
        m = ref.g_crt(k)
        if m != n:
            print("MINIMALITY MISMATCH", k, m, n); ok=False
    print("minimality checked for first 8 terms")
    # 2. scan log
    lowers=[]
    if os.path.exists(SCANLOG):
        for line in open(SCANLOG):
            line=line.strip()
            if not line.startswith("{"): continue
            try:
                obj=json.loads(line)
            except Exception:
                continue
            lowers.append(obj)
    print(f"scan records: {len(lowers)}")
    for obj in lowers:
        if obj.get("found") is not False:
            print("UNEXPECTED FOUND", obj); ok=False
        if not (obj["X"] > obj["k"]+1):
            print("BAD X", obj); ok=False
    if lowers:
        xs=[o["X"] for o in lowers]
        print(f"min X={min(xs)} max X={max(xs)}")
    # 3. lower bounds
    lb_path=os.path.join(BASE,"results","lower_bounds.json")
    if os.path.exists(lb_path):
        lb=json.load(open(lb_path))
        print(f"lower bounds: {len(lb)}")
        for k,v in lb.items():
            if not v.get("found", True) is False:
                print("BAD FOUND FLAG", k); ok=False
            if not (v["X"] > int(k)+1):
                print("BAD X", k); ok=False
    print("RESULT:", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)

if __name__=="__main__":
    main()
