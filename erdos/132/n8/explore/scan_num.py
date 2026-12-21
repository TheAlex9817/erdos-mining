#!/usr/bin/env python3
"""Erdos #132, n=8 profile {1,9,9,9}: numerical exploration.

A=(0,0), B=(1,0); a point is (i,j,s): |PA|^2=U[i], |PB|^2=U[j], y=s*h.
Squared distances are compared against U = (u,v,w).
"""
import math, random, sys

def coords(i, j, s, U):
    x = (U[i] - U[j] + 1) / 2
    h2 = U[i] - x * x
    if h2 < -1e-12:
        return None
    h = math.sqrt(max(0.0, h2))
    return (x, s * h, h)

def d2_expr(p, q, U):
    c1 = coords(*p, U); c2 = coords(*q, U)
    if c1 is None or c2 is None: return None
    x1, y1, h1 = c1; x2, y2, h2 = c2
    return (x1-x2)**2 + h1*h1 + h2*h2 - 2*p[2]*q[2]*h1*h2

def points_at(U):
    out = []
    for i in range(3):
        for j in range(3):
            for s in (1, -1):
                c = coords(i, j, s, U)
                if c is None: continue
                if c[2] < 1e-13 and s < 0: continue
                if any(abs(c[0]-coords(*p, U)[0]) < 1e-12 and abs(c[1]-coords(*p, U)[1]) < 1e-12 for p in out):
                    continue
                out.append((i, j, s))
    return out

def solve3(A, b):
    M = [row[:] + [bb] for row, bb in zip(A, b)]
    for c in range(3):
        piv = max(range(c, 3), key=lambda r: abs(M[r][c]))
        if abs(M[piv][c]) < 1e-16: return None
        M[c], M[piv] = M[piv], M[c]
        for r in range(3):
            if r != c:
                f = M[r][c] / M[c][c]
                for k in range(c, 4): M[r][k] -= f * M[c][k]
    return [M[i][3] / M[i][i] for i in range(3)]

def refine(U0, sub, iters=80):
    U = list(U0)
    pairs = [(sub[a], sub[b]) for a in range(6) for b in range(a+1, 6)]
    for it in range(iters):
        F = []
        for p, q in pairs:
            dd = d2_expr(p, q, U)
            if dd is None: return None
            t = min(U, key=lambda tt: abs(dd - tt))
            F.append(dd - t)
        eps = 1e-7
        J = []
        for p, q in pairs:
            row = []
            for kk in range(3):
                Up = U[:]; Um = U[:]
                Up[kk] += eps; Um[kk] -= eps
                dp = d2_expr(p, q, Up); dm = d2_expr(p, q, Um)
                row.append(0.0 if dp is None or dm is None else (dp - dm) / (2 * eps))
            J.append(row)
        A = [[sum(J[r][a]*J[r][b] for r in range(len(J))) for b in range(3)] for a in range(3)]
        rhs = [-sum(J[r][a]*F[r] for r in range(len(J))) for a in range(3)]
        for a in range(3): A[a][a] += 1e-10
        dx = solve3(A, rhs)
        if dx is None: return None
        for a in range(3): U[a] += dx[a]
        if any(U[a] <= 1e-9 or U[a] >= 1 - 1e-9 for a in range(3)): return None
        if max(abs(d) for d in dx) < 1e-14: break
    return U

def profile_of(U, sub, tol=1e-6):
    pts = [(0.0, 0.0)] + [(1.0, 0.0)] + [(coords(*p, U)[0], coords(*p, U)[1]) for p in sub]
    ds = []
    for a in range(8):
        for b in range(a+1, 8):
            ds.append((pts[a][0]-pts[b][0])**2 + (pts[a][1]-pts[b][1])**2)
    ds.sort()
    groups = []
    for d in ds:
        if groups and d - groups[-1][0] <= tol: groups[-1][1] += 1
        else: groups.append([d, 1])
    sizes = sorted(g[1] for g in groups)
    if sizes != [1, 9, 9, 9]: return None
    if any(g[1] == 1 and abs(g[0] - 1.0) > tol for g in groups): return None
    return [g[0] for g in groups]

def scan(U, delta=0.02, cap=200):
    pts = points_at(U)
    n = len(pts)
    cs = [coords(*p, U) for p in pts]
    adj = [[] for _ in range(n)]
    for a in range(n):
        for b in range(a+1, n):
            dd = (cs[a][0]-cs[b][0])**2 + (cs[a][1]-cs[b][1])**2
            if min(abs(dd - t) for t in U) < delta:
                adj[a].append(b); adj[b].append(a)
    res = []
    def rec(chosen, cand):
        if len(chosen) == 6:
            res.append(tuple(chosen)); return
        if len(chosen) + len(cand) < 6 or len(res) >= cap: return
        cand = list(cand)
        while cand and len(res) < cap:
            v = cand.pop()
            rec(chosen + [v], [c for c in cand if c in adj[v]])
    rec([], list(range(n)))
    return [tuple(pts[i] for i in cl) for cl in res]

def main():
    random.seed(int(sys.argv[1]) if len(sys.argv) > 1 else 0)
    trials = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
    for it in range(trials):
        a = sorted(random.uniform(0.05, 0.95) for _ in range(3))
        U = (a[0]*a[0], a[1]*a[1], a[2]*a[2])
        for sub in scan(U):
            R = refine(U, sub)
            if R is None: continue
            prof = profile_of(R, sub)
            if prof is not None:
                print("SOLUTION", R, "subset", sub, "profile", prof)
                return 0
        if it % 200 == 199: print("trial", it, flush=True)
    print("no solution found")
    return 1

if __name__ == "__main__":
    sys.exit(main())
