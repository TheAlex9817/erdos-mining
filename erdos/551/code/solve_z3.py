#!/usr/bin/env python3
"""Independent z3 encoding of "exists graph on N with no C_k and alpha < n".

Deliberately written separately from ramsey.py's CNF generator: it adds one
clause per *ordered* cyclic sequence of distinct vertices (both directions,
all rotations), which is redundant but obviously correct, and it can add the
sound symmetry break deg(0) >= deg(1) >= ... (every graph has a relabelling
with non-increasing degrees).

Usage:
  solve_z3.py N k n [--timeout-ms MS] [--sym-break-degrees] [--out r.json]
Exit code 0 on a decided answer (sat/unsat), 10 on timeout/unknown.
"""

import argparse
import itertools
import json
import sys
import time

import z3


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("N", type=int)
    ap.add_argument("k", type=int)
    ap.add_argument("n", type=int)
    ap.add_argument("--timeout-ms", type=int, default=0)
    ap.add_argument("--sym-break-degrees", action="store_true")
    ap.add_argument("--out")
    args = ap.parse_args(argv)
    N, k, n = args.N, args.k, args.n

    e = {(i, j): z3.Bool(f"e_{i}_{j}") for i in range(N) for j in range(i + 1, N)}
    s = z3.Solver()
    if args.timeout_ms:
        s.set(timeout=args.timeout_ms)

    # No C_k: every ordered cyclic sequence of k distinct vertices must miss
    # an edge.  (All rotations and both directions are added; redundant.)
    for perm in itertools.permutations(range(N), k):
        if perm[0] != min(perm):
            continue
        s.add(z3.Or([z3.Not(e[(min(a, b), max(a, b))])
                     for a, b in zip(perm, perm[1:] + perm[:1])]))

    # alpha < n: every n-subset must contain an edge.
    for sub in itertools.combinations(range(N), n):
        s.add(z3.Or([e[(a, b)] for a, b in itertools.combinations(sub, 2)]))

    if args.sym_break_degrees:
        deg = []
        for v in range(N):
            terms = []
            for u in range(N):
                if u == v:
                    continue
                key = (min(u, v), max(u, v))
                terms.append(z3.If(e[key], 1, 0))
            deg.append(z3.Sum(terms))
        for v in range(N - 1):
            s.add(deg[v] >= deg[v + 1])

    t0 = time.time()
    res = s.check()
    elapsed = time.time() - t0
    rec = {"N": N, "k": k, "n": n, "result": str(res),
           "seconds": round(elapsed, 3),
           "sym_break_degrees": args.sym_break_degrees}
    if res == z3.sat:
        m = s.model()
        edges = [[i, j] for (i, j) in sorted(e) if z3.is_true(m.eval(e[(i, j)]))]
        rec["edges"] = edges
    text = json.dumps(rec, indent=2, sort_keys=True)
    if args.out:
        with open(args.out, "w", encoding="ascii") as f:
            f.write(text + "\n")
    print(text)
    return 0 if res in (z3.sat, z3.unsat) else 10


if __name__ == "__main__":
    sys.exit(main())
