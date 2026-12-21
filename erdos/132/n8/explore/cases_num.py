#!/usr/bin/env python3
"""Erdos #132 n=8 {1,9,9,9}: enumerate discrete cases and multistart Gauss-Newton.

Case = multiset of six items (i,j,s), i,j in {0,1,2}, s in {+1,-1}:
point = (x, s*h), x=(U[i]-U[j]+1)/2, h^2=U[i]-x^2.
At most one item per (i,j,s) and at most two per (i,j) (mirror pair).
Gauge: class permutation, A<->B (i,j)->(j,i), mirror s->-s.
"""
import itertools, math, random, sys

def items(case):
    out = []
    for i in range(3):
        for j in range(3):
            for s in (1, -1):
                for _ in range(case.get((i, j, s), 0)):
                    out.append((i, j, s))
    return out

def coords(it, U):
    i, j, s = it
    x = (U[i] - U[j] + 1) / 2
    h2 = U[i] - x * x
    if h2 < -1e-9:
        return None
    h = math.sqrt(max(h2, 0.0))
    return (x, s * h, h)

def d2(p, q, U):
    c1 = coords(p, U); c2 = coords(q, U)
    if c1 is None or c2 is None: return None
    return (c1[0]-c2[0])**2 + c1[2]**2 + c2[2]**2 - 2*p[2]*q[2]*c1[2]*c2[2]

def solve3(A, b):
    M = [row[:] + [bb] for row, bb in zip(A, b)]
    for c in range(3):
        piv = max(range(c, 3), key=lambda r: abs(M[r][c]))
        if abs(M[piv][c]) < 1e-18: return None
        M[c], M[piv] = M[piv], M[c]
        for r in range(3):
            if r != c:
                f = M[r][c] / M[c][c]
                for k in range(c, 4): M[r][k] -= f * M[c][k]
    return [M[i][3] / M[i][i] for i in range(3)]

def gn(case, U0, iters=120):
    U = list(U0)
    pts = items(case)
    pairs = [(pts[a], pts[b]) for a in range(6) for b in range(a+1, 6)]
    for it in range(iters):
        F = []
        for p, q in pairs:
            dd = d2(p, q, U)
            if dd is None: return None
            t = min(U, key=lambda tt: abs(dd - tt))
            F.append(dd - t)
        eps = 1e-7
        J = []
        for p, q in pairs:
            row = []
            for k in range(3):
                Up = U[:]; Um = U[:]
                Up[k] += eps; Um[k] -= eps
                dp = d2(p, q, Up); dm = d2(p, q, Um)
                row.append(0.0 if dp is None or dm is None else (dp - dm) / (2 * eps))
            J.append(row)
        A = [[sum(J[r][a]*J[r][b] for r in range(len(J))) for b in range(3)] for a in range(3)]
        rhs = [-sum(J[r][a]*F[r] for r in range(len(J))) for a in range(3)]
        for a in range(3): A[a][a] += 1e-12
        dx = solve3(A, rhs)
        if dx is None: return None
        for a in range(3): U[a] += dx[a]
        if any(U[a] <= 0 or U[a] >= 1 for a in range(3)): return None
        if max(abs(d) for d in dx) < 1e-15: break
    # verify
    F = []
    for p, q in pairs:
        dd = d2(p, q, U)
        if dd is None: return None
        t = min(U, key=lambda tt: abs(dd - tt))
        F.append(dd - t)
    if max(abs(f) for f in F) > 1e-9: return None
    return U

def canon(case):
    best = None
    perms = list(itertools.permutations(range(3)))
    for pi in perms:
        for swap in (False, True):
            for mir in (False, True):
                img = {}
                for (i, j, s), c in case.items():
                    a, b = pi[i], pi[j]
                    if swap: a, b = b, a
                    ss = -s if mir else s
                    key = (a, b, ss)
                    img[key] = img.get(key, 0) + c
                key = tuple(sorted((k, v) for k, v in img.items() if v))
                if best is None or key < best: best = key
    return best

def enumerate_cases():
    seen = set()
    raw = 0
    # choose label counts c_ij in 0..2 summing to 6 over 9 cells
    cells = [(i, j) for i in range(3) for j in range(3)]
    def rec(t, rem, cur):
        nonlocal raw
        if t == 9:
            if rem != 0: return
            # sign patterns for the multiset
            singles = [c for c, k in cur if k == 1]
            for signs in itertools.product((1, -1), repeat=len(singles)):
                case = {}
                si = 0
                for (i, j), k in cur:
                    if k == 1:
                        case[(i, j, signs[si])] = 1; si += 1
                    elif k == 2:
                        case[(i, j, 1)] = 1; case[(i, j, -1)] = 1
                raw += 1
                f = frozenset((k, v) for k, v in case.items() if v)
                seen.add(canon(dict(f)))
            return
        i, j = cells[t]
        for k in range(min(2, rem)+1):
            if k:
                rec(t+1, rem-k, cur+[((i, j), k)])
            else:
                rec(t+1, rem, cur)
    rec(0, 6, [])
    return raw, [dict(c) for c in seen]

def main():
    raw, cases = enumerate_cases()
    print("raw sign/multiset cases:", raw)
    print("after gauge:", len(cases))
    random.seed(int(sys.argv[1]) if len(sys.argv) > 1 else 0)
    starts = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    best = (1e9, None)
    for ci, case in enumerate(cases):
        for st in range(starts):
            U0 = sorted(random.uniform(0.005, 0.995) for _ in range(3))
            R = gn(case, U0)
            if R is None: continue
            # compute class counts for the six points
            pts = items(case)
            nA = [0,0,0]; nB = [0,0,0]; k = [0,0,0]
            for p in pts:
                nA[p[0]] += 1; nB[p[1]] += 1
            bad = False
            for a in range(6):
                for b in range(a+1,6):
                    dd = d2(pts[a], pts[b], R)
                    t = min(range(3), key=lambda tt: abs(dd - R[tt]))
                    if abs(dd - R[t]) > 1e-7: bad = True; break
                    k[t] += 1
                if bad: break
            if bad: continue
            if sorted(nA[i] + nB[i] + k[i] for i in range(3)) == [9,9,9]:
                print("FULL HIT", R, case)
                return
            score = sum(abs(nA[i] + nB[i] + k[i] - 9) for i in range(3))
            if score < best[0]:
                best = (score, (R, case, nA, nB, k))
                print("near", score, R, nA, nB, k)
        if ci % 20 == 19: print("case", ci, flush=True)
    print("no full hit; best", best[0])

if __name__ == "__main__":
    main()
