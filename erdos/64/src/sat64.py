#!/usr/bin/env python3
"""sat64.py -- exact SAT encoding of the #64 design problem.

Given a cubic base graph and a library of pieces, decide whether some design
avoids every power of two (or a given set), and optionally minimize the total
number of vertices under a cap.

Encoding (sound and complete):
  x[v][o]     one-hot: base vertex v uses option o = (piece, portmap)
  y[T][i][s]  prefix DP over base cycle T: after the first i vertices the
              sum of chosen port-to-port path lengths can be s.
              y[T][0][0] is true, and
              y[T][i][s] & x[v_i][o] -> y[T][i+1][s+L]  for each path length L
              available for o at v_i on T.
              Since y is only ever forced, not guessed, any design that reaches
              a forbidden total violates (¬y[T][k][p - |T|]); and any satisfying
              assignment gives a design with no forbidden crossing length.
Piece-internal cycles are handled by filtering the library.

Run inside a venv with python-sat:
  /tmp/opencode/venv64/bin/pip install python-sat
  PYTHONPATH=src /tmp/opencode/venv64/bin/python src/sat64.py ...
"""
import sys, itertools, time
import harness64 as H
from pysat.solvers import Cadical195
from pysat.card import CardEnc, EncType


def build_options(base, library):
    opts = []
    for v in range(base.g.n):
        ov = []
        for p in library:
            for pm in p.portmaps:
                m = {}
                for ei in range(3):
                    for ej in range(3):
                        if ei != ej:
                            m[(ei, ej)] = p.smask(pm[ei], pm[ej])
                ov.append((p, pm, m))
        opts.append(ov)
    return opts


def encode(base, opts, powers, cap=None):
    top = [0]
    cnf = []

    def new():
        top[0] += 1
        return top[0]

    x = [[new() for _ in ov] for ov in opts]
    for v, ov in enumerate(opts):
        cnf.append(list(x[v]))
        for i in range(len(ov)):
            for j in range(i + 1, len(ov)):
                cnf.append([-x[v][i], -x[v][j]])
    for T in base.cycles:
        k = len(T)
        y = [dict() for _ in range(k + 1)]
        y[0][0] = new()
        cnf.append([y[0][0]])
        for i in range(k):
            v = T[i]
            prev = T[i - 1]
            nxt = T[(i + 1) % k]
            ei = base.inc[v].index(prev)
            ej = base.inc[v].index(nxt)
            for s, yv in y[i].items():
                for oi, (p, pm, m) in enumerate(opts[v]):
                    mm = m[(ei, ej)]
                    while mm:
                        low = mm & -mm
                        L = low.bit_length() - 1
                        mm ^= low
                        if s + L not in y[i + 1]:
                            y[i + 1][s + L] = new()
                        cnf.append([-yv, -x[v][oi], y[i + 1][s + L]])
        for s, yv in y[k].items():
            if (s + k) in powers:
                cnf.append([-yv])
    cap_lits = None
    if cap is not None:
        cap_lits = []
        for v, ov in enumerate(opts):
            for oi, (p, pm, m) in enumerate(ov):
                for _ in range(p.size):
                    c = new()
                    cnf.append([-x[v][oi], c])
                    cap_lits.append(c)
        enc = CardEnc.atmost(lits=cap_lits, bound=cap, top_id=top[0],
                             encoding=EncType.seqcounter)
        cnf += enc.clauses
        top[0] = max(top[0], enc.nv)
    return top[0], cnf, x


def solve(base, library, powers=None, cap=None, want_model=True):
    if powers is None:
        maxS = 0
        maxcyc = 0
        for p in library:
            if p.cycles:
                maxcyc = max(maxcyc, max(p.cycles))
            for i in range(3):
                for j in range(3):
                    if p.S[i][j]:
                        maxS = max(maxS, max(p.S[i][j]))
        bound = max(maxcyc, base.g.n + base.g.n * maxS)
        powers = H.powers_up_to(bound)
    opts = build_options(base, library)
    nv, cnf, x = encode(base, opts, powers, cap=cap)
    with Cadical195(bootstrap_with=cnf) as solver:
        sat = solver.solve()
        model = solver.get_model() if (sat and want_model) else None
    assign = None
    if sat:
        truth = set(l for l in model if l > 0)
        assign = []
        for v, ov in enumerate(opts):
            for oi, (p, pm, m) in enumerate(ov):
                if x[v][oi] in truth:
                    assign.append((p, pm))
                    break
    return sat, assign, powers


if __name__ == "__main__":
    lib = H.load_library("data/library9.json")
    q3 = H.Graph(8, [(i, i ^ (1 << b)) for i in range(8) for b in range(3) if i < (i ^ (1 << b))])
    k33 = H.Graph(6, [(i, 3 + j) for i in range(3) for j in range(3)])
    cases = [("K4", H.Graph(4, [(0,1),(0,2),(0,3),(1,2),(1,3),(2,3)])),
             ("cube", q3), ("K33", k33), ("Petersen", H.read_g6("IheA@GUAo"))]
    for name, g in cases:
        base = H.Base(g)
        t = time.time()
        sat, assign, powers = solve(base, lib, powers=None)
        print(f"{name} ({g.n} vertices): {'SAT - AVOIDER EXISTS' if sat else 'UNSAT - no design'}"
              f"  powers={sorted(powers)} time={time.time()-t:.1f}s")
        if sat:
            ok, bad, maxlen = H.design_check(base, assign, powers=None)
            print("   independent design_check:", ok, bad[:3], "maxlen", maxlen)
            print("   design:", [(p.size, pm) for p, pm in assign])
