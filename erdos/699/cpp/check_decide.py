#!/usr/bin/env python3
"""Compare the C++ decide engine with the original Python decide() on random
triples (literal domain, both variants).  Read-only on ../src."""
import random
import subprocess
import sys

sys.path.insert(0, "../src")
from search699 import decide  # noqa: E402

rng = random.Random(20261222)
triples = []
for _ in range(400):
    n = rng.randint(4, 600)
    j = rng.randint(2, n)
    i = rng.randint(1, j - 1)
    triples.append((n, i, j))
inp = "".join(f"{n} {i} {j}\n" for n, i, j in triples)
out = subprocess.run(["./build/search699", "--decide-batch"], input=inp,
                     capture_output=True, text=True, check=True).stdout
lines = out.splitlines()
bad = 0
for line, (n, i, j) in zip(lines, triples):
    parts = line.split()
    assert (int(parts[0]), int(parts[1]), int(parts[2])) == (n, i, j)
    g_cpp, cge, cgt = parts[3], int(parts[4]), int(parts[5])
    g_py, _, c_ge = decide(n, i, j, "ge")
    g_py2, _, c_gt = decide(n, i, j, "gt")
    assert g_py == g_py2
    if g_cpp != str(g_py) or cge != int(c_ge) or cgt != int(c_gt):
        bad += 1
        print("MISMATCH", (n, i, j), (g_cpp, cge, cgt), (g_py, c_ge, c_gt))
print(f"decide cross-check: {len(triples)} triples x 2 variants, {bad} mismatches")
sys.exit(1 if bad else 0)
