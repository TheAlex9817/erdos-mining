"""Checks the lower bounds. Standard library only.
1. data/witnesses_F4.txt: for each n <= 89 the set has the stated size and all its products of 4 distinct elements are distinct (the definition).
2. data/witnesses_g.txt: for each 9 <= n <= 63 all subset products of B are distinct, and |B| = F_4(n) - 1.
   If a prime q divides exactly one element b of B, the exponent of q in a product tells if b is in the subset. So b can be taken out, and the
   products of B are distinct if and only if those of the rest are. What remains has at most 12 elements and is enumerated.
   For n <= 24 all subsets of B itself are also enumerated.
3. The set {1} u B is checked from the definition for r = 4 (Proposition 1)."""
import os, sys
from itertools import combinations
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
def read(f):
    W = {}
    for l in open(os.path.join(D, f)):
        if l[0] == '#': continue
        a, b = l.split(':'); n, k = map(int, a.split()); A = [int(x) for x in b.split()]
        if n in W or len(A) != k or len(set(A)) != k or min(A) < 1 or max(A) > n: sys.exit(f'FAIL {f}: bad line for n = {n}')
        W[n] = A
    return W
def good4(A):
    s = set()
    for a, b, c, d in combinations(A, 4):
        p = a*b*c*d
        if p in s: return False
        s.add(p)
    return True
def distinct(B):
    s = {1}
    for x in B:
        t = {x*p for p in s}
        if s & t: return False
        s |= t
    return True
primes = [p for p in range(2, 90) if all(p % q for q in range(2, p))]
def peel(B):
    B = list(B)
    while True:
        b = next((m[0] for m in ([x for x in B if x % q == 0] for q in primes) if len(m) == 1), None)
        if b is None: return B
        B.remove(b)
F, G, bad, core, full = read('witnesses_F4.txt'), read('witnesses_g.txt'), [], 0, 0
if sorted(F) != list(range(1, 90)) or sorted(G) != list(range(9, 64)): sys.exit('FAIL: some n is missing')
f = {n: len(A) for n, A in F.items()}
bad += [('F4', n) for n, A in F.items() if not good4(A)]
for n, B in G.items():
    R = peel(B); core = max(core, len(R))
    if 1 in B or len(B) != f[n] - 1 or len(R) > 12 or not distinct(R) or not good4([1] + B): bad.append(('g', n))
    if n <= 24:
        full += 1
        if not distinct(B): bad.append(('g, all subsets', n))
if any(not 0 <= f[n] - f[n - 1] <= 1 for n in range(2, 90)): bad.append('steps')
extra = [4, 9, 16, 25, 32, 49, 64, 81]
if any(f[n] != 1 + sum(p <= n for p in primes) + sum(e <= n for e in extra) for n in f): bad.append('formula')
print('F_4 witnesses: 89 sets, n = 1..89, checked from the definition; sizes', f[1], 'to', f[89])
print('g witnesses:', len(G), 'sets, n = 9..63, size F_4(n) - 1; at most', core, 'elements left after peeling;', full, 'sets also enumerated in full')
print('size = 1 + pi(n) + #{m <= n : m in {4, 9, 16, 25, 32, 49, 64, 81}} for all n <= 89')
print('FAIL ' + str(bad) if bad else 'witnesses: all correct'); sys.exit(bool(bad))
