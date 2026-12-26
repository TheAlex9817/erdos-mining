#!/usr/bin/env python3
"""Independent verification of Erdos #693 / OEIS A391118 census values.

Recomputes a(n)=max gap for a sample of n using a plain Python sieve
(different code path from code/census) and checks against results/a_n.txt.
Also checks the OEIS b-file for n=3..1000.
"""
import random, sys, os

def a_python(n):
    size = n*n
    arr = bytearray(size+1)
    for d in range(n+1, 2*n):
        for x in range(d, size+1, d):
            arr[x] = 1
    last = None
    maxgap = 0
    for x in range(n, size+1):
        if arr[x]:
            if last is not None:
                g = x - last
                if g > maxgap:
                    maxgap = g
            last = x
    return maxgap

def load_results(path):
    d = {}
    with open(path) as f:
        for line in f:
            line=line.strip()
            if not line: continue
            n,v = line.split()
            d[int(n)] = int(v)
    return d

def main():
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    res_path = os.path.join(base, "results", "a_n.txt")
    # build combined if needed
    if not os.path.exists(res_path):
        # concatenate parts
        parts = [os.path.join(base,"results","part1.txt"),
                 os.path.join(base,"results","part2.txt")]
        with open(res_path,"w") as out:
            for p in parts:
                if os.path.exists(p):
                    out.write(open(p).read())
    data = load_results(res_path)
    print("loaded", len(data), "values")

    # OEIS check
    oeis_path = os.path.join(base, "logs", "b391118.txt")
    # fallback to sources
    if not os.path.exists(oeis_path):
        oeis_path = "/tmp/opencode/693/sources/b391118.txt"
    mism = 0
    checked = 0
    if os.path.exists(oeis_path):
        with open(oeis_path) as f:
            for line in f:
                line=line.strip()
                if not line: continue
                n,v = line.split()
                n=int(n); v=int(v)
                if n in data:
                    checked += 1
                    if data[n] != v:
                        mism += 1
                        if mism < 10:
                            print("OEIS MISMATCH", n, data[n], v)
        print("OEIS checked:", checked, "mismatches:", mism)
    else:
        print("OEIS b-file not found, skipping")

    # Python independent recomputation sample
    bad = 0
    # all small n <= 300
    sample = list(range(3, 301))
    random.seed(12345)
    sample += random.sample(range(301, 2001), 15)
    sample = sorted(set(sample))
    for n in sample:
        if n not in data:
            print("MISSING", n); bad+=1; continue
        got = a_python(n)
        if got != data[n]:
            bad += 1
            print("VERIFY MISMATCH", n, "python=", got, "census=", data[n])
    print("Python independent sample:", len(sample), "checked, bad=", bad)
    if bad or mism:
        print("RESULT: FAIL")
        sys.exit(1)
    print("RESULT: PASS")

if __name__ == "__main__":
    main()
