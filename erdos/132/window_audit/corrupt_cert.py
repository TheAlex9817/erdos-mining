#!/usr/bin/env python3
"""corrupt_cert.py -- adversarial tests for verify_cert.py.

Usage: python3 corrupt_cert.py <certificate.txt> <outdir>

Writes corrupted copies of a certificate:
  bad_reason.txt : one leaf reason replaced by COUNT.  COUNT cannot hold
                   there: the leaf belongs to a case that reached a split,
                   so at the root cnt[t] >= 0 for every t, and cnt does not
                   depend on the box.
  bad_box.txt    : one leaf bound moved by one fixed-point unit (2^-60).
  bad_drop.txt   : one leaf record deleted (incomplete tree).
Run verify_cert.py on each: every one must be REJECTED.
"""
import os
import sys

def main():
    cert, outdir = sys.argv[1], sys.argv[2]
    lines = open(cert).read().splitlines()
    os.makedirs(outdir, exist_ok=True)

    # index of N records, grouped per case: case -> list of line indices
    cases = []
    cur = None
    for idx, line in enumerate(lines):
        p = line.split()
        if not p:
            continue
        if p[0] == "CASE":
            cur = []
            cases.append(cur)
        elif p[0] == "N":
            cur.append(idx)

    # a case with more than one node passed every prune (incl. COUNT) at the root
    big = next(c for c in cases if len(c) > 1)
    leaf = next(i for i in big if lines[i].split()[-1] != "SPLIT")

    # 1. reason corruption
    p = lines[leaf].split()
    p[-1] = "COUNT"
    bad = lines[:]
    bad[leaf] = " ".join(p)
    open(os.path.join(outdir, "bad_reason.txt"), "w").write("\n".join(bad) + "\n")

    # 2. box corruption: move one bound by one unit
    p = lines[leaf].split()
    vals = [int(x, 16) for x in p[1:-1]]
    q = 1                                   # hi of class 0
    vals[q] = vals[q] + 1 if vals[q] < (1 << 60) else vals[q] - 1
    p[1:-1] = [f"{v:016x}" for v in vals]
    bad = lines[:]
    bad[leaf] = " ".join(p)
    open(os.path.join(outdir, "bad_box.txt"), "w").write("\n".join(bad) + "\n")

    # 3. delete a leaf record
    bad = lines[:]
    del bad[leaf]
    open(os.path.join(outdir, "bad_drop.txt"), "w").write("\n".join(bad) + "\n")

    print(f"corrupted copies written to {outdir}/: bad_reason.txt bad_box.txt bad_drop.txt")
    print(f"(corrupted line {leaf + 1}: {lines[leaf][:60]}...)")

if __name__ == "__main__":
    main()
