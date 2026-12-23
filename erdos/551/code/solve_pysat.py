#!/usr/bin/env python3
"""Solve a DIMACS CNF with PySAT and optionally log a DRAT proof.

Requires python-sat (pip install python-sat).  The DRAT proof written with
--proof is checkable with drat-trim against the same CNF.

Usage:
  solve_pysat.py f.cnf --solver glucose4 [--proof p.drat] [--out r.json]
                 [--N N --k K --n n]
With --N/--k/--n and a SAT answer, the model is decoded into a witness
record for R(C_k,K_n) > N (verified by ramsey.py's independent checker).
"""

import argparse
import hashlib
import json
import sys
import time

from pysat.solvers import Solver

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from ramsey import edge_var_map, witness_record  # noqa: E402


def read_dimacs(path):
    nv = None
    clauses = []
    with open(path, "r", encoding="ascii") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("c"):
                continue
            if line.startswith("p"):
                _, _, nv, nc = line.split()
                nv, nc = int(nv), int(nc)
                continue
            lits = [int(x) for x in line.split()]
            if lits and lits[-1] == 0:
                lits.pop()
            clauses.append(lits)
    assert nv is not None and len(clauses) == nc
    return nv, clauses


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cnf")
    ap.add_argument("--solver", default="glucose4")
    ap.add_argument("--proof")
    ap.add_argument("--out")
    ap.add_argument("--N", type=int)
    ap.add_argument("--k", type=int)
    ap.add_argument("--n", type=int)
    args = ap.parse_args(argv)

    nv, clauses = read_dimacs(args.cnf)
    t0 = time.time()
    s = Solver(name=args.solver, with_proof=bool(args.proof))
    for c in clauses:
        s.add_clause(c)
    status = s.solve()
    elapsed = time.time() - t0

    rec = {
        "cnf": args.cnf,
        "cnf_sha256": sha256_file(args.cnf),
        "solver": args.solver,
        "status": "sat" if status else "unsat",
        "seconds": round(elapsed, 3),
        "variables": nv,
        "clauses": len(clauses),
    }
    if status:
        model = s.get_model()
        rec["model_true_vars"] = [v for v in model if v > 0]
        if args.N is not None:
            ev = edge_var_map(args.N)
            true = set(rec["model_true_vars"])
            edges = [[i, j] for (i, j), v in sorted(ev.items()) if v in true]
            rec["witness"] = witness_record(args.N, args.k, args.n, edges)
            if not rec["witness"]["ok"]:
                raise SystemExit("SOLVER MODEL IS NOT A VALID WITNESS")
    else:
        if args.proof:
            proof = s.get_proof()
            with open(args.proof, "w", encoding="ascii") as f:
                for line in proof:
                    f.write(line + "\n")
            rec["proof"] = args.proof
            rec["proof_lines"] = len(proof)
            rec["proof_sha256"] = sha256_file(args.proof)
    s.delete()
    text = json.dumps(rec, indent=2, sort_keys=True)
    if args.out:
        with open(args.out, "w", encoding="ascii") as f:
            f.write(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
