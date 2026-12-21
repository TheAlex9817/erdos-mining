#!/usr/bin/env python3
"""Adversarial cross-validation of the odd-covering encodings.

Compares, on small cases: brute force (ground truth), bitset backtracking
and the z3 inclusion-exclusion encoding.  Any SAT answer is re-verified
exhaustively with verify_cover.
"""
import sys
import random
sys.path.insert(0, 'src')
from oddcover import (brute_force, verify_cover, enumerate_critical_sets,
                      CoverSolver, lcm_list)
from z3_cover import solve_ie


def main():
    cases = [[2, 3, 6], [2, 3, 4, 6, 12], [2, 3, 4, 12], [3, 5],
             [3, 7, 11, 21], [5, 7, 9, 11]]
    for M in (15, 21):
        for S, _, _ in enumerate_critical_sets(M):
            cases.append(list(S))
    random.seed(7)
    odds = list(range(3, 26, 2))
    for _ in range(12):
        cases.append(sorted(random.sample(odds, random.randint(2, 4))))

    seen, rows = set(), []
    mismatches = sat_witnesses = 0
    for S in cases:
        t = tuple(S)
        if t in seen:
            continue
        seen.add(t)
        bf, prod = brute_force(S)
        bf_v = 'sat' if bf is not None else ('unsat' if isinstance(prod, int) else 'skip')
        ie_out = solve_ie(S, 3000)
        ie_v = ie_out['result']
        L = lcm_list(S)
        if L <= 10**6:
            sv = CoverSolver(S, node_limit=20000).solve()
            bs_v = 'sat' if sv is not None else 'unsat'
        else:
            bs_v = 'skip'
        row = {'S': S, 'L': L, 'brute': bf_v, 'bitset': bs_v, 'ie': ie_v}
        if bf is not None:
            ok, why = verify_cover(S, bf)
            row['bf_verified'] = ok
            if not ok:
                row['bf_why'] = why
        if ie_v == 'sat':
            sat_witnesses += 1
            w = {int(k): v for k, v in ie_out['witness'].items()}
            ok, why = verify_cover(S, w)
            row['ie_witness_verified'] = ok
            row['ie_why'] = why
            if not ok:
                row['MISMATCH'] = True
                mismatches += 1
        verdicts = [v for v in (bf_v, bs_v, ie_v) if v in ('sat', 'unsat')]
        if len(set(verdicts)) > 1:
            mismatches += 1
            row['MISMATCH'] = True
        rows.append(row)

    for row in rows:
        if row.get('MISMATCH') or row['ie'] == 'sat' or row['brute'] == 'sat':
            print(row)
    print(f"\ncases={len(rows)} sat_answers={sat_witnesses} mismatches={mismatches}")
    return 0 if mismatches == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
