#!/usr/bin/env python3
"""Decide edge-colourability of linear spaces with z3, an independent solver.

Reads spaces (one per line: decimal line masks on points 0..v-1) and for each
prints SAT (with an explicit colouring re-checked by the script) or UNSAT.

Usage: verify_z3.py --v 13 spaces13.txt [--colors 13]
"""
import argparse
import sys

import z3


def check_space(lines, points, colors):
    m = len(lines)
    col = [z3.Int(f"c{i}") for i in range(m)]
    s = z3.Solver()
    for c in col:
        s.add(c >= 0, c < colors)
    for i in range(m):
        for j in range(i + 1, m):
            if lines[i] & lines[j]:
                s.add(col[i] != col[j])
    r = s.check()
    if r == z3.sat:
        model = s.model()
        colouring = [model[c].as_long() for c in col]
        # independent re-check of the returned colouring
        for i in range(m):
            for j in range(i + 1, m):
                if lines[i] & lines[j] and colouring[i] == colouring[j]:
                    return "BAD-CERT", None
        return "SAT", colouring
    if r == z3.unsat:
        return "UNSAT", None
    return "UNKNOWN", None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--v", type=int, required=True)
    ap.add_argument("--colors", type=int)
    ap.add_argument("--max", type=int, default=10 ** 9)
    ap.add_argument("file")
    a = ap.parse_args()
    colors = a.colors if a.colors else a.v
    sat = unsat = 0
    for n, ln in enumerate(open(a.file)):
        if n >= a.max:
            break
        lines = [int(t) for t in ln.split()]
        res, colouring = check_space(lines, a.v, colors)
        if res == "SAT":
            sat += 1
        elif res == "UNSAT":
            unsat += 1
            print("UNSAT:", lines)
        elif res == "BAD-CERT":
            print("BAD CERTIFICATE:", lines)
            return 1
        else:
            print("UNKNOWN:", lines)
    print(f"spaces={sat + unsat} sat={sat} unsat={unsat} colours={colors}")
    return 0 if unsat == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
