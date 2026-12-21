#!/usr/bin/env python3
import sys
"""Extract the 128 undecided cases (61 capped + 67 survivor) of the k=5 sweep."""
import re
caps, survs = [], []
for line in open("run1.log"):
    m = re.match(r"CAP case=(\d+)", line)
    if m: caps.append(int(m.group(1)))
    m = re.match(r"SURVIVOR case=(\d+)", line)
    if m: survs.append(int(m.group(1)))
print(f"capped={len(caps)} survivors={len(survs)} total={len(caps)+len(survs)}")
lines = open(sys.argv[1] if len(sys.argv) > 1 else "../window/orbits_k5.txt").readlines()
assert len(lines) == 111949, len(lines)
cases = sorted(caps + survs)
assert len(set(cases)) == len(cases)
with open("cases_undecided.txt", "w") as f:
    for c in cases: f.write(lines[c])
with open("undecided_kinds.txt", "w") as f:
    for c in cases: f.write(f"{c} {'CAP' if c in caps else 'SURV'}\n")
# cross-check the survivor cases against window/survivor_cases.txt (as sets of labels)
import itertools
def parse_case(txt):
    v = list(map(int, txt.split()))
    return tuple(sorted(tuple(v[3*t:3*t+3]) for t in range(len(v)//3)))
mine = set(parse_case(lines[c]) for c in survs)
ref = set(parse_case(l) for l in open("../window/survivor_cases.txt"))
print("survivor set equals window/survivor_cases.txt:", mine == ref)
