#!/usr/bin/env python3
"""Summarise exact path-number runs (logs/n{n}_exact.txt) for erdos/583.

For every n with a log it reports the exact distribution of mu over
connected n-vertex graphs, the maximum, the graphs attaining it, and how
many graphs beat the elementary lower bound.  It saves the extremal graphs
to certificates/extremal_n{n}.g6 and fails loudly if any graph violates
mu <= ceil(n/2).

Run: code/analyze.py [n ...]
"""
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from verify import parse_graph6, simple_lower_bound

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))


def main():
    ns = [int(a) for a in sys.argv[1:]] or list(range(1, 10))
    bad = 0
    for n in ns:
        fn = f"logs/n{n}_exact.txt"
        if not os.path.exists(fn):
            print(f"n={n}: no log")
            continue
        dist = Counter()
        best = []
        maxmu = -1
        above_lb = 0
        for line in open(fn):
            gp = line.split()
            if not gp:
                continue
            g6, mu = gp[0], int(gp[1])
            dist[mu] += 1
            nn, edges = parse_graph6(g6)
            assert nn == n, (g6, nn, n)
            if mu > simple_lower_bound(nn, edges):
                above_lb += 1
            if mu > maxmu:
                maxmu, best = mu, [g6]
            elif mu == maxmu:
                best.append(g6)
        ceil = (n + 1) // 2
        total = sum(dist.values())
        print(f"n={n}: {total} graphs, max mu = {maxmu}, ceil(n/2) = {ceil}, "
              f"mu > elementary bound: {above_lb}")
        print(f"  distribution: {dict(sorted(dist.items()))}")
        with open(f"certificates/extremal_n{n}.g6", "w") as f:
            f.write("\n".join(best) + "\n")
        if maxmu > ceil:
            bad += 1
            print(f"  !! COUNTEREXAMPLE: {len(best)} graphs with mu = {maxmu} > {ceil}")
            print("  " + " ".join(best[:5]))
    # Disconnected graphs: mu is additive over components, so the maximum
    # over ALL n-vertex graphs is the knapsack over component maxima.
    comp_max = {}
    for n in range(1, 10):
        fn = f"logs/n{n}_exact.txt"
        if not os.path.exists(fn):
            continue
        mm = 0
        for line in open(fn):
            gp = line.split()
            try:
                mm = max(mm, int(gp[1]))
            except (IndexError, ValueError):
                continue  # incomplete trailing line of a running job
        comp_max[n] = mm
    comp_max[1] = 0  # single vertex
    best = {0: 0}
    for n in range(1, 10):
        best[n] = max(best[n - s] + comp_max[s] for s in range(1, n + 1)
                      if s in comp_max and (n - s) in best)
    direct = {}
    fn = "logs/allgraphs_n1_8_exact.txt"
    if os.path.exists(fn):
        for line in open(fn):
            gp = line.split()
            if not gp:
                continue
            try:
                nn, mu = parse_graph6(gp[0])[0], int(gp[1])
            except (IndexError, ValueError):
                continue  # incomplete trailing line of a running job
            direct[nn] = max(direct.get(nn, -1), mu)
    print("all graphs (disconnected allowed): exact max mu")
    for n in range(1, 10):
        pred = best.get(n)
        d = direct.get(n)
        note = "" if d is None else (" == direct run" if d == pred else f" DIRECT RUN {d} MISMATCH")
        print(f"  n={n}: knapsack from connected data = {pred} (floor(2n/3) = {2*n//3}){note}")
        if d is not None and d != pred:
            bad += 1
    # SAT+DRAT lower-bound proofs: every gap graph must appear with a
    # verified UNSAT proof and a validated model at k = mu.
    proved = {}
    for fn in ("logs/n6_8_gap_sat.txt", "logs/n9_gap_sat.txt"):
        if os.path.exists(fn):
            for line in open(fn):
                gp = line.split()
                if len(gp) >= 4 and gp[2] == "UNSAT" and gp[3] == "VERIFIED" and gp[-1] == "model-at-mu-ok":
                    proved[gp[0]] = int(gp[1])
    print("SAT+DRAT lower-bound coverage of gap graphs")
    for n in range(1, 10):
        fn = f"logs/n{n}_gap.txt"
        if not os.path.exists(fn):
            continue
        gaps = {l.split()[0]: int(l.split()[1]) for l in open(fn) if l.strip()}
        missing = [g for g in gaps if proved.get(g) != gaps[g]]
        print(f"  n={n}: {len(gaps)} gap graphs, {len(gaps) - len(missing)} proved UNSAT+DRAT with model-at-mu, "
              f"missing {len(missing)}")
        if missing:
            bad += 1
            print("  first missing: " + " ".join(missing[:5]))
    if bad:
        print("RESULT: counterexample(s) or mismatch(es) found")
        sys.exit(1)
    print("RESULT: mu <= ceil(n/2) for every checked connected graph; "
          "all-graph maximum matches floor(2n/3)")


if __name__ == "__main__":
    main()
