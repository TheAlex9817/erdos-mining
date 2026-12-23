#!/usr/bin/env python3
"""Decide quarantined hard colouring instances (from sweep13_*.txt.hard) with z3.

For each hard space, z3 decides 13-edge-colourability exactly.  A SAT answer
carries an explicit colouring which this script re-checks independently; an
UNSAT answer is reported with the space (a counterexample witness would need
manual confirmation, since the main run assumes none exists).

Usage: decide_hard.py --v 13 [--colors 13] [files...]
Writes <file>.decided: one line per space: "SAT <masks> : <colours>" or
"UNSAT <masks>".
"""
import argparse
import glob
import sys

import z3


def decide(lines, colors):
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
        for i in range(m):
            for j in range(i + 1, m):
                if lines[i] & lines[j] and colouring[i] == colouring[j]:
                    return "BAD", None
        return "SAT", colouring
    if r == z3.unsat:
        return "UNSAT", None
    return "UNKNOWN", None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--v", type=int, required=True)
    ap.add_argument("--colors", type=int)
    ap.add_argument("files", nargs="*")
    a = ap.parse_args()
    colors = a.colors if a.colors else a.v
    files = a.files or sorted(glob.glob("sweep*.txt.hard"))
    sat = unsat = 0
    for path in files:
        out = open(path + ".decided", "w")
        for ln in open(path):
            lines = [int(t) for t in ln.split()]
            if not lines:
                continue
            res, colouring = decide(lines, colors)
            if res == "SAT":
                sat += 1
                out.write("SAT " + " ".join(map(str, lines)) + " : " +
                          " ".join(map(str, colouring)) + "\n")
            elif res == "UNSAT":
                unsat += 1
                out.write("UNSAT " + " ".join(map(str, lines)) + "\n")
            else:
                out.write("UNKNOWN " + " ".join(map(str, lines)) + "\n")
        out.close()
    print(f"spaces decided: sat={sat} unsat={unsat}")
    return 0 if unsat == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
