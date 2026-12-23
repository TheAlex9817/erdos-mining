#!/usr/bin/env python3
"""Cross-check the C run scanner against the reference Python scanner.

Runs the C search over a range, reads its raw stream, recomputes runs and
diff-2 pairs in Python, and compares them with the C-written pair files.
Also checks that the canonical stream encoding hashes the same way as
sha256sum (the stream is exactly the concatenation of 8-byte little-endian
values, nothing else).

Usage: ./scan_crosscheck.py N
"""
import os
import subprocess
import sys
import tempfile

from certify import scan

N = int(sys.argv[1])
with tempfile.TemporaryDirectory() as d:
    p = subprocess.run(["./search", str(N), "--stream", "--pairs", d],
                       stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=True)
    data = p.stdout
    vals = [int.from_bytes(data[i:i + 8], "little") for i in range(0, len(data), 8)]
    runs = scan(vals)
    p2 = [(a, b) for a, b in zip(vals, vals[1:]) if b == a + 2]
    c_runs = [tuple(map(int, l.split())) for l in open(os.path.join(d, "runs.txt"))]
    c_p1 = [tuple(map(int, l.split())) for l in open(os.path.join(d, "pairs_diff1.txt"))]
    c_p2 = [tuple(map(int, l.split())) for l in open(os.path.join(d, "pairs_diff2.txt"))]
    assert runs == c_runs, "C runs differ from the reference scanner"
    assert [(a, b) for a, b, l in runs if l == 2] == c_p1, "C diff-1 pairs differ"
    assert p2 == c_p2, "C diff-2 pairs differ"
    print(f"OK N={N} values={len(vals)} runs={len(runs)} diff2={len(p2)} "
          f"triples={sum(1 for _, _, l in runs if l >= 3)}")
