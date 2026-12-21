#!/usr/bin/env python3
"""Test the individualisation/refinement canonical form.

Required property (and the one the orbit search relies on): the key is
invariant under vertex relabelling, so isomorphic colourings get the same
key and non-isomorphic ones may share it only if they are isomorphic
(dedupe by key is then both complete and duplicate-free).  It is a
canonical form in this sense, not necessarily the lexicographic minimum
over all m! orders (the refinement order is itself invariant and fixes
which orders are explored).
"""
import random
import enumerate_n7 as E

random.seed(3)
ok = True
for trial in range(200):
    n = random.randint(2, 7)
    colour = {}
    for j in range(1, n):
        for i in range(j):
            colour[(i, j)] = random.randint(0, 2)
    cf = E.canonical_form(colour, n)
    for _ in range(3):
        perm = list(range(n))
        random.shuffle(perm)
        permuted = {}
        for (i, j), l in colour.items():
            a, b = perm[i], perm[j]
            permuted[(min(a, b), max(a, b))] = l
        if E.canonical_form(permuted, n) != cf:
            ok = False
            print("NOT INVARIANT", colour, perm)
    # the key must be the edge tuple of some vertex order
    orders = set()
    from itertools import permutations
    if n <= 5:
        for order in permutations(range(n)):
            orders.add(tuple(colour[(min(order[i], order[j]), max(order[i], order[j]))]
                             for j in range(n) for i in range(j)))
        if cf not in orders:
            ok = False
            print("KEY NOT ATTAINED", colour, cf)
print("test_canonical:", "ALL OK" if ok else "FAILURES")
