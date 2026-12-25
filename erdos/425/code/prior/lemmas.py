"""Checks of the lemmas of the paper by full enumeration for small n, and on random sets for larger n. Not a proof; the proofs are in the paper.
Standard library only."""
import random, sys
from functools import reduce
from itertools import combinations
from math import gcd, prod
bad = 0
def report(name, cases, fails):
    global bad; bad += fails; print(('ok   ' if not fails else 'FAIL ') + f'{name}: {cases} cases, {fails} failures')
def good(A, r):
    P = [prod(c) for c in combinations(A, r)]; return len(P) == len(set(P))
def relation(A, k):                                   # disjoint X, Y in A with |X| = |Y| = k and equal products?
    L = {}
    for c in combinations(A, k):
        for t in L.setdefault(prod(c), []):
            if not set(t) & set(c): return True
        L[prod(c)].append(c)
    return False
def free(A): return not any(relation(A, k) for k in (2, 3, 4))
prime = lambda p: p > 1 and all(p % d for d in range(2, p))
# Lemma 1, in both directions, and Lemma 2 (duality): all subsets of {1..12} with at least 2 elements
c1 = c2 = c3 = f1 = f2 = f3 = 0
for m in range(2, 13):
    for A in combinations(range(1, 13), m):
        g = {r: good(A, r) for r in range(1, m)}; g[m] = True; R = {k: relation(A, k) for k in range(2, m//2 + 1)}
        for r in range(2, m + 1):
            if not any(R.get(k) for k in range(2, r + 1)): c1 += 1; f1 += not g[r]
            for k in range(2, r + 1):
                if m >= r + k and g[r]: c2 += 1; f2 += R.get(k, False)
            if r < m: c3 += 1; f3 += g[r] != g[m - r]
report('Lemma 1(i), no relation => distinct r-products', c1, f1); report('Lemma 1(ii), distinct r-products and |A| >= r + k => no k-relation', c2, f2)
report('Lemma 2, r <-> |A| - r', c3, f3)
E = (3, 5, 8, 9, 10, 12); report('the bound 7 for r = 4 is sharp: {3,5,8,9,10,12} is good for r = 4 and has a 3-relation', 1, int(not (good(E, 4) and relation(E, 3))))
# Reductions, on ALL relation-free subsets of {1..n}
def pattern(A, p): return [x//p for x in A if x % p == 0]
def rebuild(A, old, new, pats):                       # patterns pats[i] on the primes new[i]; the rest of A does not change
    return frozenset([x for x in A if all(x % p for p in old)] + [p*c for p, C in zip(new, pats) for c in C])
for n in range(7, 16):
    L = [()]
    for x in range(1, n + 1): L += [A + (x,) for A in L if free(A + (x,))]
    S = set(map(frozenset, L)); top = max(map(len, L)); q = [p for p in range(2, n + 1) if prime(p) and p*p > n]; med = [p for p in q if 2*p <= n]; f = [0]*5
    before = max(len(A) for A in S if n not in A); f[0] = not before <= top <= before + 1 or (top > before and any(n not in A for A in S if len(A) == top))
    for A in S:
        for p in range(2, n + 1):                     # solitary or missing multiple -> p
            if prime(p) and len(pattern(A, p)) <= 1: f[1] += frozenset([x for x in A if x % p] + [p]) not in S
        P = [pattern(A, p) for p in q]
        f[2] += rebuild(A, q, q, [[c//reduce(gcd, C) for c in C] for C in P]) not in S
        for i, j in combinations(range(len(q)), 2):
            if n//q[i] == n//q[j]: T = P[:]; T[i], T[j] = P[j], P[i]; f[3] += rebuild(A, q, q, T) not in S
    G = [max(len(A) for A in S if all(x % p for x in A for p in q[i:])) for i in range(len(med) + 1)]
    for i in range(1, len(med) + 1):                  # shift lemma
        D = [len(A) for A in S if all(x % p for x in A for p in q[i:]) and all(len(pattern(A, p)) >= 2 for p in q[:i])]
        f[4] += G[i] != max([G[i - 1] + 1] + D)
    report(f'reductions for n = {n} (step; solitary; gcd; exchange; shift, G = {G}), relation-free sets', len(S), sum(f))
# The change of patterns as an equivalence, on random sets: relations before <=> relations after
random.seed(425); cases = fails = withrel = 0
for _ in range(3000):
    n = random.randint(16, 60); A = random.sample(range(1, n + 1), random.randint(6, 11)); q = [p for p in range(2, n + 1) if prime(p) and p*p > n]
    P = [pattern(A, p) for p in q]; a = free(A); withrel += not a
    B = rebuild(A, q, q, [[c//reduce(gcd, C) for c in C] for C in P]); cases += 1; fails += free(B) != a or len(B) != len(A)
    m = sorted((C for C in P if C), key=max, reverse=True); B = rebuild(A, q, q, m); cases += 1; fails += free(B) != a or len(B) != len(A) or max(B) > n   # all patterns moved to the smallest primes
report(f'patterns divided by their gcd, or moved to the smallest primes, on 3000 random sets with n <= 60 ({withrel} with relations)', cases, fails)
print('lemmas: all correct' if not bad else 'lemmas: FAIL'); sys.exit(bool(bad))
