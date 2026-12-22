#!/usr/bin/env python3
"""Independent verifier for an extremal-family certificate.

Reads lines 'n r k' and 'FAMILY e1 e2 ...' (edge ids in lexicographic order of
r-subsets of range(n)) and checks, by exhaustive search over disjoint edges:
  - edges are distinct r-subsets of [n]
  - the matching number is <= k-1  (so the family is admissible)
  - prints the family size (a certified lower bound ex(n,M_{r,k}) >= size)

Usage: verify_family.py certificate.txt
"""
import sys
from itertools import combinations

def max_matching(edges, r):
    # exact maximum matching by DFS over edges, returns size
    best = 0
    def rec(i, used, cnt):
        nonlocal best
        if cnt + (len(edges) - i) <= best:
            return
        if cnt > best:
            best = cnt
        for j in range(i, len(edges)):
            e = edges[j]
            if used & e:
                continue
            rec(j + 1, used | e, cnt + 1)
    rec(0, 0, 0)
    return best

def main(path):
    n = r = k = None
    fam = None
    for line in open(path):
        t = line.split()
        if not t:
            continue
        if t[0] == 'FAMILY':
            fam = [int(x) for x in t[1:]]
        elif len(t) == 3 and t[0].isdigit():
            n, r, k = map(int, t)
    assert n is not None and fam is not None, "missing header or FAMILY"
    allE = [sum(1 << v for v in e) for e in combinations(range(n), r)]
    edges = [allE[i] for i in fam]
    assert len(set(edges)) == len(edges), "duplicate edges"
    nu = max_matching(edges, r)
    print(f"n={n} r={r} k={k} size={len(edges)} matching_number={nu} "
          f"{'ADMISSIBLE' if nu <= k - 1 else 'NOT ADMISSIBLE'}")
    assert nu <= k - 1

if __name__ == '__main__':
    main(sys.argv[1])
