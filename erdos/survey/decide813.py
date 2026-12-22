import sys, itertools, time
from z3 import *

def build(n, clique_bound, every=7):
    E = {}
    for i in range(n):
        for j in range(i+1, n):
            E[i, j] = Bool(f'e_{i}_{j}')
    s = Solver()
    # clique number < clique_bound  (no K_clique_bound)
    for T in itertools.combinations(range(n), clique_bound):
        lits = [E[min(a,b), max(a,b)] for a, b in itertools.combinations(T, 2)]
        s.add(Not(And(lits)))
    # every `every` vertices contain a triangle
    for S in itertools.combinations(range(n), every):
        tris = []
        for a, b, c in itertools.combinations(S, 3):
            tris.append(And(E[a,b] if a<b else E[b,a], E[a,c] if a<c else E[c,a], E[b,c] if b<c else E[c,b]))
        s.add(Or(tris))
    return s, E

if __name__ == '__main__':
    n = int(sys.argv[1]); cb = int(sys.argv[2]); lim = int(sys.argv[3]) if len(sys.argv)>3 else 600000
    s, E = build(n, cb)
    s.set('timeout', lim)
    t=time.time(); r = s.check(); print('result', r, 'time', round(time.time()-t,2))
    if r == sat:
        m = s.model()
        edges = [(i,j) for (i,j) in E if is_true(m.eval(E[i,j]))]
        print('edges', len(edges))
        print(' '.join(f'{i}-{j}' for i,j in edges))
