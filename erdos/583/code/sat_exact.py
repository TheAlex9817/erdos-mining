#!/usr/bin/env python3
"""Independent lower-bound proofs with SAT + DRAT certificates, plus a
per-graph validation of the encoding.

For a graph G with claimed path number mu, proves UNSAT of
"E(G) is partitioned into at most mu-1 simple paths" by:
  1. encoding into CNF (variables x_P, one per simple path P of G;
     for each edge exactly one path containing it; at most mu-1 paths),
  2. solving with CaDiCaL (tools/bin/cadical),
  3. checking CaDiCaL's DRAT refutation with drat-trim (tools/bin/drat-trim).

To make sure the CNF really encodes the intended statement, the SAME
encoder is then run at k = mu, where it must be SAT, and the returned model
is decoded back into a set of paths and checked directly (simple paths,
edge-disjoint, covering E(G)).  So each line reports a two-sided check:

    <graph6> <mu> UNSAT VERIFIED model-at-mu-ok

A SAT answer at k = mu-1, or a failed model check, is an error.

Encodings:
  exactly-one: pairwise clauses when an edge lies on few paths, otherwise a
               sequential counter;
  at-most-k:   sequential counter.

Usage: code/sat_exact.py [--jobs J] [--timeout S] < lines "graph6 mu"
"""
import os
import subprocess
import sys
import tempfile
import multiprocessing as mp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CADICAL = os.path.join(ROOT, "..", "tools", "bin", "cadical")
DRAT = os.path.join(ROOT, "..", "tools", "bin", "drat-trim")

sys.path.insert(0, HERE)
from verify import parse_graph6, all_paths  # noqa: E402

PAIRWISE_LIMIT = 300


class CNF:
    def __init__(self):
        self.nv = 0
        self.clauses = []

    def var(self):
        self.nv += 1
        return self.nv

    def add(self, *lits):
        self.clauses.append(lits)

    def exactly_one(self, lits):
        self.add(*lits)  # at least one
        if len(lits) <= PAIRWISE_LIMIT:
            for a in range(len(lits)):
                for b in range(a + 1, len(lits)):
                    self.add(-lits[a], -lits[b])
        else:  # sequential counter for at-most-one
            s = [self.var() for _ in range(len(lits))]
            self.add(-lits[0], s[0])
            for i in range(1, len(lits)):
                self.add(-lits[i], s[i])
                self.add(-s[i - 1], s[i])
                self.add(-lits[i], -s[i - 1])

    def at_most(self, lits, k):
        if k >= len(lits):
            return
        if k == 0:
            for l in lits:
                self.add(-l)
            return
        s = [[self.var() for _ in range(k)] for _ in range(len(lits))]
        self.add(-lits[0], s[0][0])
        for j in range(1, k):
            self.add(-s[0][j])
        for i in range(1, len(lits)):
            self.add(-lits[i], s[i][0])
            self.add(-s[i - 1][0], s[i][0])
            for j in range(1, k):
                self.add(-lits[i], -s[i - 1][j - 1], s[i][j])
                self.add(-s[i - 1][j], s[i][j])
            self.add(-lits[i], -s[i - 1][k - 1])

    def write(self, f):
        f.write(f"p cnf {self.nv} {len(self.clauses)}\n")
        for c in self.clauses:
            f.write(" ".join(map(str, c)) + " 0\n")


def build_cnf(paths, nedges, k, n):
    cnf = CNF()
    x = {P: cnf.var() for P in paths}
    for i in range(nedges):
        cnf.exactly_one([x[P] for P in paths if (P >> i) & 1])
    cnf.at_most([x[P] for P in paths], k)
    # Redundant counting constraint: k paths have total length nedges and
    # each has at most n-1 edges, so every chosen path has length at least
    # nedges - (k-1)(n-1).
    minlen = nedges - (k - 1) * (n - 1)
    if minlen > 1:
        for P in paths:
            if P.bit_count() < minlen:
                cnf.add(-x[P])
    return cnf, x


def run_cadical(cnf, td, timeout, proof=None):
    cf = os.path.join(td, f"g{cnf.nv}.cnf")
    with open(cf, "w") as f:
        cnf.write(f)
    cmd = [CADICAL, "-q", cf]
    if proof:
        cmd.append(proof)
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return "TIMEOUT", cf, None
    if r.returncode == 10:
        model = set()
        for line in r.stdout.splitlines():
            if line.startswith("v"):
                for tok in line[1:].split():
                    v = int(tok)
                    if v > 0:
                        model.add(v)
        return "SAT", cf, model
    if r.returncode == 20:
        return "UNSAT", cf, None
    return "ERROR", cf, None


def check_model(paths, edges, model, x):
    chosen = [P for P in paths if x[P] in model]
    used = 0
    for P in chosen:
        deg = {}
        par = {}

        def find(a):
            while par[a] != a:
                par[a] = par[par[a]]
                a = par[a]
            return a

        for ei in range(len(edges)):
            if (P >> ei) & 1:
                u, v = edges[ei]
                for w in (u, v):
                    deg[w] = deg.get(w, 0) + 1
                    par.setdefault(w, w)
                a, b = find(u), find(v)
                if a != b:
                    par[a] = b
        roots = {find(w) for w in par}
        if len(roots) != 1:
            return False, "chosen set is disconnected"
        if sum(1 for d in deg.values() if d == 1) != 2 or any(d > 2 for d in deg.values()):
            return False, "chosen set is not a path"
        used |= P
    if used != (1 << len(edges)) - 1:
        return False, "model does not cover all edges"
    if sum(P.bit_count() for P in chosen) != used.bit_count():
        return False, "model reuses edges"
    return True, f"{len(chosen)} paths"


def check_one(args):
    line, timeout = args
    parts = line.split()
    g6, mu = parts[0], int(parts[1])
    n, edges = parse_graph6(g6)
    paths = all_paths(n, edges)
    with tempfile.TemporaryDirectory() as td:
        # lower bound: UNSAT at mu-1 with checked DRAT proof
        cnf, x = build_cnf(paths, len(edges), mu - 1, n)
        pf = os.path.join(td, "g.drat")
        st, cf, _ = run_cadical(cnf, td, timeout, proof=pf)
        if st == "SAT":
            return f"{g6} {mu} SAT-CONTRADICTS-C"
        if st != "UNSAT":
            return f"{g6} {mu} {st}"
        d = subprocess.run([DRAT, cf, pf], capture_output=True, text=True,
                           timeout=timeout)
        if "VERIFIED" not in d.stdout:
            return f"{g6} {mu} UNSAT PROOF-FAILED"
        # encoding validation: SAT at mu, model decoded and checked
        cnf2, x2 = build_cnf(paths, len(edges), mu, n)
        st2, _, model = run_cadical(cnf2, td, timeout)
        if st2 != "SAT":
            return f"{g6} {mu} UNSAT VERIFIED model-at-mu-{st2}"
        ok, why = check_model(paths, edges, model, x2)
        if not ok:
            return f"{g6} {mu} UNSAT VERIFIED model-at-mu-BAD({why})"
        return f"{g6} {mu} UNSAT VERIFIED model-at-mu-ok"


def main():
    jobs = 1
    timeout = 600
    argv = sys.argv[1:]
    if "--jobs" in argv:
        jobs = int(argv[argv.index("--jobs") + 1])
    if "--timeout" in argv:
        timeout = int(argv[argv.index("--timeout") + 1])
    lines = [l.strip() for l in sys.stdin if l.strip()]
    work = [(l, timeout) for l in lines]
    if jobs > 1:
        with mp.Pool(jobs) as pool:
            for out in pool.imap(check_one, work, chunksize=1):
                print(out, flush=True)
    else:
        for w in work:
            print(check_one(w), flush=True)


if __name__ == "__main__":
    main()
