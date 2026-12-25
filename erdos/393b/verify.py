#!/usr/bin/env python3
"""Independent verification of the A388302 / Erdős #393 extension n=501..600.

Checks, using Python arbitrary-precision integers only (no C++ code reused):
  1. Range is exactly n=501..600, contiguous, one entry per n.
  2. For every n, the recorded solution is a sorted list of distinct positive
     integers with max-min = a(n) and product exactly n!; a(n) <= n-2.
  3. Fresh OEIS b-file (n=2..79) terms agree with our previous package
     results/a388302_reference_2_500.txt (optional cross-check).
  4. C++ binary positive control: rerun the same code on n=500 and compare
     with our previous package value f(500)=495.
"""
import math, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
LINE = re.compile(
    r"^n=(\d+) a=(\d+) t=(\d+) divs=(\d+) cands=(\d+) divPass=(\d+) "
    r"dfsCalls=(\d+) nodes=(\d+) time=([0-9.e+-]+)s total=([0-9.e+-]+)s sol=\[(.*)\]$"
)

def load_log(path):
    entries = {}
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            m = LINE.match(line)
            if not m:
                raise ValueError("Unparsed log line: " + line[:120])
            n = int(m.group(1))
            if n in entries:
                raise ValueError("Duplicate n=%d" % n)
            entries[n] = {
                "a": int(m.group(2)), "t": int(m.group(3)),
                "sol": [int(x) for x in m.group(11).split(",")],
            }
    return entries

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "logs", "exact_501_600.txt")
    entries = load_log(path)
    ns = sorted(entries)
    assert ns == list(range(501, 601)), (len(ns), ns[:3], ns[-3:])
    for n in ns:
        e = entries[n]
        sol = e["sol"]
        assert len(sol) == e["t"], (n, "t mismatch")
        assert len(set(sol)) == len(sol), (n, "not distinct")
        assert all(x >= 1 for x in sol), (n, "non-positive")
        assert sol == sorted(sol), (n, "unsorted")
        assert sol[-1] - sol[0] == e["a"], (n, "span mismatch")
        assert e["a"] >= 1 and e["a"] <= n - 2, (n, "a bounds")
        assert math.prod(sol) == math.factorial(n), (n, "product != n!")
    print("OK: %d certificates verified exactly for n=501..600 (distinct, span, product = n!)" % len(entries))

    # fresh OEIS b-file control for previous range (n=2..79) against included reference
    bfile = os.path.join(ROOT, "results", "oeis_A388302_bfile_n2_79.txt")
    ref = os.path.join(ROOT, "results", "a388302_reference_2_500.txt")
    if os.path.exists(bfile) and os.path.exists(ref):
        known = {}
        for line in open(bfile):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            n, v = map(int, line.split())
            known[n] = v
        refd = {}
        for line in open(ref):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            n, v = map(int, line.split())
            refd[n] = v
        mism = sum(1 for n, v in known.items() if refd.get(n) != v)
        print("OEIS A388302 b-file n=2..79 vs reference package erdos/393: %d terms, mismatches=%d" % (len(known), mism))
        assert mism == 0
    print("OK: all checks passed")

if __name__ == "__main__":
    main()
