#!/usr/bin/env python3
"""Adversarial check of the shifting lemma used as symmetry reduction:

for EVERY r-uniform family H on n vertices (n,r tiny), the full shifting
process ends in a shifted family H' with |H'| >= |H| and nu(H') <= nu(H).

If this failed for any family, neither emc_exact nor the 'shifted' mode of
emc_z3 would be exact.
"""
from itertools import combinations
import sys

def shift_fully(n, r, H):
    H = set(H)
    changed = True
    while changed:
        changed = False
        for i in range(n):
            for j in range(i + 1, n):
                for e in list(H):
                    if j in e and i not in e:
                        f = tuple(sorted([v for v in e if v != j] + [i]))
                        if f not in H:
                            H.remove(e); H.add(f); changed = True
    return H

def is_shifted(n, r, H):
    for e in H:
        for i in range(n):
            for j in range(i + 1, n):
                if j in e and i not in e:
                    f = tuple(sorted([v for v in e if v != j] + [i]))
                    if f not in H:
                        return False
    return True

def matching_number(H):
    HL = sorted(H); best = 0
    def rec(i, used, c):
        nonlocal best
        if c + (len(HL) - i) <= best: return
        best = max(best, c)
        for j in range(i, len(HL)):
            sj = set(HL[j])
            if used & sj: continue
            rec(j + 1, used | sj, c + 1)
    rec(0, set(), 0)
    return best

def main():
    Emax = int(sys.argv[1]) if len(sys.argv) > 1 else 15
    ok = True
    for n in range(3, 8):
        for r in range(2, n + 1):
            allE = list(combinations(range(n), r))
            if len(allE) > Emax:
                continue
            bad = 0
            for mask in range(1 << len(allE)):
                H = {allE[i] for i in range(len(allE)) if mask >> i & 1}
                nu = matching_number(H)
                H2 = shift_fully(n, r, H)
                if not (is_shifted(n, r, H2) and len(H2) >= len(H) and matching_number(H2) <= nu):
                    bad += 1
                    if bad <= 3:
                        print(f"COUNTEREXAMPLE n={n} r={r} H={sorted(H)} -> {sorted(H2)} nu={nu}")
            print(f"n={n} r={r} E={len(allE)} families={1<<len(allE)} violations={bad}")
            ok = ok and bad == 0
    print("SHIFTING LEMMA:", "OK on tested range" if ok else "FAILED")

if __name__ == "__main__":
    main()
