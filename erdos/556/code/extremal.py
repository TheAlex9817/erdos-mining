#!/usr/bin/env python3
"""Erdos #556 support: exact extremal-number certificates.

Builds the CNF for "there is a C_n-free graph on N vertices with at least
k edges" and runs CaDiCaL on it (DRAT proof) for the UNSAT case.

Why this matters for R_3(C_n):
  if ex(N, C_n) <= M then in any 3-colouring of K_N with no monochromatic
  C_n each colour class has at most M edges, so C(N,2) <= 3M must hold.
  For N = 11, n = 4, M = 18: 55 > 54, hence R_3(C_4) <= 11.

Encoding: one variable per edge, one negative clause per n-cycle (as in
ramsey556.py), and a sequential counter (Sinz) for "at most
C(N,2)-k edges absent", i.e. at least k present.

Usage:
  extremal.py N n k outdir
"""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ramsey556 as R  # noqa: E402

TOOLS = os.path.abspath(os.path.join(HERE, "..", "..", "tools", "bin"))
CADICAL = os.path.join(TOOLS, "cadical")
DRATTRIM = os.path.join(TOOLS, "drat-trim")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def at_most_seq(lits, k, nxt):
    """Sinz sequential counter: at most k of lits are true.
    nxt() returns a fresh variable index."""
    if k == 0:
        return [(-l,) for l in lits]
    s = [[0] * (k + 1) for _ in range(len(lits) + 1)]
    for i in range(len(lits) + 1):
        for j in range(1, min(i, k) + 1):
            s[i][j] = nxt()
    cl = []
    for i in range(1, len(lits) + 1):
        cl.append((-lits[i - 1], s[i][1]))
        if i > 1:
            cl.append((-s[i - 1][1], s[i][1]))
        for j in range(2, min(i, k) + 1):
            cl.append((-lits[i - 1], -s[i - 1][j - 1], s[i][j]))
            if i > j:
                cl.append((-s[i - 1][j], s[i][j]))
        if i > k:
            cl.append((-lits[i - 1], -s[i - 1][k]))
    return cl


def build_cnf(N, n, k, path):
    edges, index = R.edge_list(N)
    E = len(edges)
    nxt = [E]

    def fresh():
        nxt[0] += 1
        return nxt[0]

    clauses = []
    for cyc in R.n_cycles(n, N):
        ids = [index[(min(a, b), max(a, b))] for (a, b) in cyc]
        clauses.append(tuple(-(e + 1) for e in ids))
    neg = [-(e + 1) for e in range(E)]
    clauses.extend(at_most_seq(neg, E - k, fresh))
    nv = nxt[0]
    with open(path, "w", encoding="ascii") as f:
        f.write("c C_%d-free graph on %d vertices with at least %d edges\n"
                % (n, N, k))
        f.write("p cnf %d %d\n" % (nv, len(clauses)))
        for cl in clauses:
            f.write(" ".join(map(str, cl)) + " 0\n")
    return nv, len(clauses)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("N", type=int)
    ap.add_argument("n", type=int)
    ap.add_argument("k", type=int)
    ap.add_argument("outdir")
    ap.add_argument("--timeout", type=float, default=None)
    args = ap.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    base = os.path.join(args.outdir, "ex_N%d_c%d_k%d" % (args.N, args.n, args.k))
    cnf, drat = base + ".cnf", base + ".drat"
    clog, tlog = base + ".cadical.log", base + ".drat-trim.log"
    rjson = base + ".result.json"

    t0 = time.time()
    nv, nc = build_cnf(args.N, args.n, args.k, cnf)
    print("CNF %s: %d vars, %d clauses (%.1fs)"
          % (cnf, nv, nc, time.time() - t0))
    rec = {"N": args.N, "n": args.n, "k": args.k,
           "cnf": os.path.basename(cnf), "cnf_vars": nv, "cnf_clauses": nc,
           "cnf_sha256": sha256(cnf)}
    t0 = time.time()
    with open(clog, "w", encoding="ascii") as f:
        try:
            proc = subprocess.run([CADICAL, "--binary=false", "-q", cnf, drat],
                                  stdout=f, stderr=subprocess.STDOUT,
                                  timeout=args.timeout)
            rc = proc.returncode
        except subprocess.TimeoutExpired:
            rc = None
    rec["seconds"] = round(time.time() - t0, 1)
    if rc is None:
        rec["status"] = "timeout"
    elif rc == 10:
        rec["status"] = "sat"
        # decode an edge set for the record
        lits = []
        with open(clog, encoding="ascii") as f:
            for line in f:
                line = line.strip()
                if line.startswith("v"):
                    lits.extend(int(t) for t in line[1:].split() if int(t) != 0)
        true = set(l for l in lits if l > 0)
        edges, _ = R.edge_list(args.N)
        chosen = [edges[e] for e in range(len(edges)) if e + 1 in true]
        rec["edges"] = len(chosen)
        rec["edge_list"] = chosen
        if os.path.exists(drat):
            os.remove(drat)
    elif rc == 20:
        rec["status"] = "unsat"
        with open(tlog, "w", encoding="ascii") as f:
            p2 = subprocess.run([DRATTRIM, cnf, drat], stdout=f,
                               stderr=subprocess.STDOUT, timeout=args.timeout)
        txt = open(tlog, encoding="ascii", errors="replace").read()
        rec["drat_trim_verified"] = "s VERIFIED" in txt
        rec["drat_trim_rc"] = p2.returncode
        rec["drat_sha256"] = sha256(drat)
        rec["drat_bytes"] = os.path.getsize(drat)
    else:
        rec["status"] = "error"
        rec["returncode"] = rc
    with open(rjson, "w", encoding="ascii") as f:
        json.dump(rec, f, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps({k: rec[k] for k in rec if k != "edge_list"},
                     indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
