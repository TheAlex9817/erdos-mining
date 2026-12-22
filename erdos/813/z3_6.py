import sys, itertools, time
from z3 import *
n = int(sys.argv[1]); lim = int(sys.argv[2]) if len(sys.argv) > 2 else 120000
E = {}
for i in range(n):
    for j in range(i+1, n): E[i, j] = Bool(f'e_{i}_{j}')
s = Solver()
# K4-free
for T in itertools.combinations(range(n), 4):
    s.add(Not(And([E[min(a,b), max(a,b)] for a, b in itertools.combinations(T, 2)])))
# every 6-set contains a triangle
for S in itertools.combinations(range(n), 6):
    tris = []
    for a, b, c in itertools.combinations(S, 3):
        tris.append(And(E[a, b], E[a, c], E[b, c]))
    s.add(Or(tris))
s.set('timeout', lim)
t = time.time(); r = s.check(); print('result', r, 'time', round(time.time()-t, 2))
if r == sat:
    m = s.model(); edges = [(i, j) for (i, j) in E if is_true(m.eval(E[i, j]))]
    print('edges', len(edges)); print(' '.join(f'{i}-{j}' for i, j in edges))
