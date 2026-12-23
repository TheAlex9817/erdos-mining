#!/usr/bin/env python3
"""Independent verifier for linear spaces and their edge colourings.

Reads a file of spaces, one per line: each line is a space on points
0..v-1, given as decimal masks of its lines.  For every space it checks

  (a) linearity: every pair of points lies on exactly one line;
  (b) v-edge-colourability of the hypergraph (lines meeting in a point get
      different colours), by a plain backtracking search with no shared code
      with the C++ census.

Usage:
  verify_sample.py --v 8 spaces8.txt            # colour with 8 colours
  verify_sample.py --v 7 --colors 6 k7.txt      # colour with 6 colours
  verify_sample.py --self-test                 # planted positive/negative cases

Exit code 0 when every space is valid and colourable (or, for the
non-colourability self-test, when the expected failure is observed).
"""
import argparse
import sys


def check_linear(space, v):
    cov = {}
    for L in space:
        pts = [p for p in range(v) if (L >> p) & 1]
        if len(pts) < 2:
            return False, "line of size < 2"
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                pr = (pts[i], pts[j])
                if pr in cov:
                    return False, f"pair {pr} on lines {cov[pr]} and {L}"
                cov[pr] = L
    for a in range(v):
        for b in range(a + 1, v):
            if (a, b) not in cov:
                return False, f"pair {(a, b)} uncovered"
    return True, ""


def colorable(space, colors):
    """Exact edge colouring by plain backtracking, most constrained line first."""
    lines = list(space)
    m = len(lines)
    meets = [set(j for j in range(m) if j != i and lines[i] & lines[j]) for i in range(m)]
    order = sorted(range(m), key=lambda i: -len(meets[i]))
    colour = [-1] * m

    def rec(k):
        if k == m:
            return True
        i = order[k]
        used = {colour[j] for j in meets[i] if colour[j] >= 0}
        for c in range(colors):
            if c in used:
                continue
            colour[i] = c
            if rec(k + 1):
                return True
            colour[i] = -1
        return False

    return rec(0)


def load(path):
    out = []
    for ln in open(path):
        ln = ln.strip()
        if not ln:
            continue
        out.append(tuple(int(t) for t in ln.split()))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--v", type=int)
    ap.add_argument("--colors", type=int)
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("file", nargs="?")
    a = ap.parse_args()

    if a.self_test:
        # K_7 as pair lines: needs 7 colours, impossible with 6
        k7 = tuple((1 << i) | (1 << j) for i in range(7) for j in range(i + 1, 7))
        ok, why = check_linear(k7, 7)
        if not ok:
            print("SELF-TEST FAILED: K7 not linear:", why)
            return 1
        if not colorable(k7, 7):
            print("SELF-TEST FAILED: K7 not 7-colourable")
            return 1
        if colorable(k7, 6):
            print("SELF-TEST FAILED: K7 unexpectedly 6-colourable")
            return 1
        # K5 as pair lines: needs 5 colours, impossible with 4
        k5 = tuple((1 << i) | (1 << j) for i in range(5) for j in range(i + 1, 5))
        if colorable(k5, 4) or not colorable(k5, 5):
            print("SELF-TEST FAILED: K5 colouring wrong")
            return 1
        # a non-linear hypergraph must be rejected by check_linear
        ok, _ = check_linear((3, 5, 7), 3)
        if ok:
            print("SELF-TEST FAILED: non-linear hypergraph accepted")
            return 1
        print("SELF-TEST OK (K7: 7 yes / 6 no, K5: 5 yes / 4 no, non-linear rejected)")
        return 0

    if not a.file or a.v is None:
        print("need --v and a file")
        return 2
    colors = a.colors if a.colors is not None else a.v
    spaces = load(a.file)
    bad = noncol = 0
    for s in spaces:
        ok, why = check_linear(s, a.v)
        if not ok:
            bad += 1
            print("INVALID:", s, why)
            continue
        if not colorable(s, colors):
            noncol += 1
            print("NONCOLORABLE:", s)
    print(f"spaces={len(spaces)} invalid={bad} noncolorable={noncol} colours={colors}")
    return 0 if (bad == 0 and noncol == 0) else 1


if __name__ == "__main__":
    sys.exit(main())
