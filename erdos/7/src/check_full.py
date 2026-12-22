#!/usr/bin/env python3
"""Decide whether the full set of odd moduli 3,5,...,M can cover Z.

If the full set T_M cannot cover Z, then no subset S of T_M can cover Z:
any covering assignment on S extends to a covering assignment on T_M by
giving the extra moduli arbitrary residues.  Therefore this decides whether
there is any odd covering system (with distinct moduli > 1) all of whose
moduli are at most M.
"""
import sys, time
sys.path.insert(0, 'src')
from oddcover import CoverSolver, lcm_list, verify_cover
from fractions import Fraction

def main():
    if len(sys.argv) < 2:
        print('usage: check_full.py M [node_limit] [timeout_s]')
        return 2
    M = int(sys.argv[1])
    node_limit = int(sys.argv[2]) if len(sys.argv) > 2 else None
    timeout_s = float(sys.argv[3]) if len(sys.argv) > 3 else None
    S = list(range(3, M + 1, 2))
    L = lcm_list(S)
    sm = sum(Fraction(1, m) for m in S)
    t0 = time.time()
    solver = CoverSolver(S, node_limit=node_limit,
                         deadline=(time.time() + timeout_s) if timeout_s else None)
    sol = solver.solve()
    dt = time.time() - t0
    print(f'M={M} moduli={S} L={L} sum={float(sm):.12f} nodes={solver.nodes} '
          f'timed_out={solver.timed_out} time_s={dt:.3f}')
    if sol is not None:
        ok, why = verify_cover(S, sol)
        print('SAT', ok, why, sol)
        return 1
    if solver.timed_out:
        print('UNKNOWN (timeout/node limit)')
        return 2
    print('UNSAT: no odd covering system with all moduli <=', M)
    return 0

if __name__ == '__main__':
    sys.exit(main())
