#!/usr/bin/env python3
"""Node-for-node equivalence harness: runs two engines on every validation
suite and compares SUMMARY / SURVIVOR / CAP lines (elapsed normalised,
thread-racy PENT counters ignored).  Exit 0 iff everything matches."""
import re, subprocess, sys

REF, OPT = sys.argv[1], sys.argv[2]
TESTS = [
    ("k3",          ["search", "cases_k3.txt", "2", "7", "7", "200000", "40", "1", "-1", "16", "0"]),
    ("k4",          ["search", "cases_k4.txt", "3", "9", "9", "9", "200000", "40", "1", "-1", "16", "0"]),
    ("undecided128",["search", "cases_undecided.txt", "4", "11", "11", "11", "11", "20000000", "40", "1", "-1", "16", "0"]),
    ("glued",       ["search", "control_glued.txt", "1", "5", "100000", "40", "1", "-1", "1", "0"]),
    ("octagon",     ["search", "control_octagon.txt", "3", "8", "8", "8", "200000", "24", "0", "3", "1", "0"]),
    ("sample300",   ["search", "sample300.txt", "5", "13", "13", "13", "13", "13", "200000", "40", "1", "-1", "16", "0"]),
    ("case298",     ["search", "case298.txt", "5", "13", "13", "13", "13", "13", "2000000", "52", "1", "-1", "1", "0"]),
    ("k6_50",       ["search", "cases_k6_random.txt", "5", "13", "13", "13", "13", "13", "200000", "40", "1", "-1", "16", "0"]),
]

def run(engine, args):
    r = subprocess.run([engine] + args, capture_output=True, text=True)
    out = []
    for l in (r.stdout + r.stderr).splitlines():
        if "PENT" in l: continue
        if re.search(r"SUMMARY|SURVIVOR|CAP |MISMATCH", l):
            out.append(re.sub(r"elapsed=[0-9.]+s", "elapsed=X", l))
    return r.returncode, sorted(out)

fail = 0
for name, args in TESTS:
    a = run(REF, args)
    b = run(OPT, args)
    ok = (a == b)
    fail |= not ok
    print(f"{name:14s} {'EQUAL' if ok else 'DIFFERENT'}  rc={a[0]}/{b[0]}  lines={len(a[1])}")
    if not ok:
        for x, y in zip(a[1], b[1]):
            if x != y: print("  ref:", x, "\n  opt:", y)
        if len(a[1]) != len(b[1]):
            print("  ref lines:", a[1]); print("  opt lines:", b[1])
print("EQUIVALENCE:", "PASS" if not fail else "FAIL")
sys.exit(1 if fail else 0)
