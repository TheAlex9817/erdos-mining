#!/usr/bin/env python3
"""The lemma endpoint t = 4 (b = 2a, only degenerate triangles) and t = 1.

t = 1: all pairwise distances equal; then G(1) = 1/2 H has rank n-1, so the
rank<=2 test already excludes n >= 4 (and an equilateral set has <= 3 points).
t = 4: check every colouring of n = 6 exactly at t = 4."""
from fractions import Fraction as F
from itertools import combinations
import twodist as T

def det3_num(M, idx):
    a, b, c = idx
    return (M[a][a]*(M[b][b]*M[c][c] - M[b][c]*M[c][b])
            - M[a][b]*(M[b][a]*M[c][c] - M[b][c]*M[c][a])
            + M[a][c]*(M[b][a]*M[c][b] - M[b][b]*M[c][a]))

def feasible_at(n, bits, t):
    G = T.gram(n, bits)
    M = [[T.peval(G[i][j], F(t)) for j in range(n)] for i in range(n)]
    if any(M[i][i] < 0 for i in range(n)): return False
    for i, j in combinations(range(n), 2):
        if M[i][i]*M[j][j] - M[i][j]*M[i][j] < 0: return False
    for idx in combinations(range(n), 3):
        if det3_num(M, idx) != 0: return False
    return True

n = 6
pairs = list(combinations(range(n), 2))
bad = 0
for mask in range(1 << len(pairs)):
    bits = {frozenset(p): (mask >> b) & 1 for b, p in enumerate(pairs)}
    if feasible_at(n, bits, 4): bad += 1
print(f"n=6, t=4: {bad} colourings feasible (lemma needs 0)", flush=True)
print("t=1: G(1)=1/2 H has rank n-1 >= 3 for n=6, excluded by the rank test", flush=True)
