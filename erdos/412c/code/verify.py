#!/usr/bin/env python3
"""Independent verification for A216200 extension to 3e8 (412c)."""
import os, re, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def sigma_sieve(N):
    s = [0]*(N+1)
    for d in range(1, N+1):
        for m in range(d, N+1, d):
            s[m] += d
    return s

def a_upto(N):
    s = sigma_sieve(N)
    indeg = [0]*(N+1)
    for x in range(2, N+1):
        if s[x] <= N:
            indeg[s[x]] += 1
    c = 0; res = {}
    for n in range(1, N+1):
        c += indeg[n]; res[n] = n - c
    return res

def load_vals(path):
    vals = {}
    for line in open(path):
        line = line.strip()
        if not line: continue
        if line.startswith('n=') or line.startswith('N='):
            parts = line.replace('n=', '').replace('N=', '').split()
            n = int(parts[0]); a = int(parts[1].split('=')[1])
            vals[n] = a
    return vals

def main():
    errs = 0
    def chk(cond, msg):
        nonlocal errs
        if not cond:
            errs += 1; print("FAIL:", msg)

    vals = load_vals(os.path.join(BASE, "results", "a_3e8.txt"))
    prior = load_vals(os.path.join(BASE, "results", "reference_a_2e8.txt"))
    print("loaded checkpoints:", len(vals), "prior:", len(prior))

    # 1) Prefix checkpoints equal 412b values
    for n in sorted(prior):
        chk(vals.get(n) == prior[n], f"prefix mismatch at {n}: {vals.get(n)} vs {prior[n]}")
    print("prefix checkpoints matched 412b:", len(prior))

    # 2) Published OEIS checkpoints
    published = {1000000: 327165, 10000000: 3272134}
    for n, exp in published.items():
        chk(vals.get(n) == exp, f"published mismatch at {n}")
    print("published OEIS checkpoints matched: 1e6, 1e7")

    # 3) Small independent Python sieve
    r = a_upto(200000)
    for n, exp in [(100, 33), (1000, 333), (10000, 3282), (100000, 32739), (200000, 65447)]:
        chk(r[n] == exp, f"python brute mismatch at {n}: {r[n]} vs {exp}")
    chk(vals.get(200000) == r[200000], "milestone 200000 vs python")
    print("independent Python sieve up to 200000 matches all published checkpoints and milestone")

    # 4) New checkpoints and monotonicity
    chk(vals.get(250000000) == 81814638, "a(250M)")
    chk(vals.get(300000000) == 98175337, "a(300M)")
    chk(vals[300000000] > vals[200000000], "growth 200M->300M")
    print("new checkpoints: a(250M)=%d a(300M)=%d" % (vals[250000000], vals[300000000]))

    # 5) Overflow and memory diagnostics from stderr log
    log = open(os.path.join(BASE, "logs", "run_stderr.log")).read()
    ms = re.search(r'DIAG max_sigma=(\d+)', log)
    mi = re.search(r'DIAG max_indeg=(\d+)', log)
    me = re.search(r'elapsed=([0-9.]+) maxrss=(\d+)', log)
    chk(ms is not None and int(ms.group(1)) < 2**32, "max_sigma uint32")
    chk(mi is not None and int(mi.group(1)) < 2**32, "max_indeg uint32")
    chk(me is not None and int(me.group(2)) < 4*1024*1024, "maxrss < 4GB")
    print("overflow diagnostics: max_sigma=%s max_indeg=%s elapsed=%s maxrss=%s KB" %
          (ms.group(1) if ms else None, mi.group(1) if mi else None,
           me.group(1) if me else None, me.group(2) if me else None))

    # 6) Full checkpoint list sanity (output contains final N)
    chk(vals.get(300000000) == 98175337, "final N")
    print("ALL CHECKS PASSED" if errs == 0 else f"CHECKS FAILED ({errs})")
    return 0 if errs == 0 else 1

if __name__ == "__main__":
    sys.exit(main())
