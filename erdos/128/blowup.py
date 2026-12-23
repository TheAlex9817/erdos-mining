#!/usr/bin/env python3
"""Blow-up analysis for Erdos #128.

If B is a triangle-free base graph on p vertices and G is its blow-up with
parts of sizes a_1..a_p (n = sum a_i), then a k-set S with |S n V_i| = c_i has
e(S) = sum_{ij in E(B)} c_i c_j, and G is triangle-free.  Hence if

    phi(B) := min { sum_{ij in E(B)} y_i y_j : y in [0,1]^p, sum y_i = p/2 }

is strictly larger than p^2/50, the blow-up with equal large parts is a
counterexample to #128 (for suitable n, by integrality).

This script computes phi(B) numerically (multi-start pairwise coordinate
descent) and exactly (enumeration of KKT active sets with Fractions) and
reports phi(B)/p^2 against 1/50.
"""
import itertools
import random
from fractions import Fraction

# ---------------------------------------------------------------- utilities

def adj_from_edges(p, edges):
    adj = [0] * p
    for u, v in edges:
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    return adj


def edges_from_adj(adj):
    return [(i, j) for i in range(len(adj)) for j in range(i + 1, len(adj)) if (adj[i] >> j) & 1]


def is_triangle_free(adj):
    p = len(adj)
    for i in range(p):
        for j in range(i + 1, p):
            if (adj[i] >> j) & 1 and adj[i] & adj[j]:
                return False
    return True


def quad(y, E):
    return sum(y[i] * y[j] for i, j in E)


# ------------------------------------------------- numeric minimisation

def _project(y, total):
    p = len(y)
    y = list(y)
    for _ in range(200):
        d = (total - sum(y)) / p
        y = [min(1.0, max(0.0, v + d)) for v in y]
        if abs(sum(y) - total) < 1e-13:
            break
    return y


def _pair_sweep(adj, y):
    p = len(adj)
    for _ in range(1000):
        moved = False
        for i in range(p):
            for j in range(i + 1, p):
                s = y[i] + y[j]
                if s <= 0:
                    continue
                ai = sum(y[k] for k in range(p) if k != j and (adj[i] >> k) & 1)
                aj = sum(y[k] for k in range(p) if k != i and (adj[j] >> k) & 1)
                aij = 1 if (adj[i] >> j) & 1 else 0
                lo = max(0.0, s - 1.0)
                hi = min(1.0, s)
                if aij:
                    t = (ai - aj + aij * s) / (2 * aij)
                else:
                    # f(t) = ai t + aj (s-t): decreasing in t iff ai < aj
                    t = hi if ai < aj else (lo if ai > aj else y[i])
                t = min(hi, max(lo, t))
                if abs(t - y[i]) > 1e-15:
                    moved = True
                    y[i], y[j] = t, s - t
        if not moved:
            break
    return y


def phi_numeric(adj, starts=200, seed=0):
    p = len(adj)
    E = edges_from_adj(adj)
    total = p / 2.0
    rng = random.Random(seed)
    best, besty = float("inf"), None
    for it in range(starts):
        if it == 0:
            y = [0.5] * p
        elif it == 1 and p % 2 == 0:
            # half the vertices at 1: try every independent-ish start below
            y = _project([rng.random() for _ in range(p)], total)
        else:
            y = _project([rng.random() for _ in range(p)], total)
        y = _pair_sweep(adj, y)
        c = quad(y, E)
        if c < best - 1e-12:
            best, besty = c, y[:]
    return best, besty


# ---------------------------------------------------- exact minimisation

def phi_exact(adj):
    """Exact phi(B) as a Fraction, by enumerating supports.

    Enumerate Z (0<y<1) and F (y=1): y on Z solves A_ZZ y = lam 1 with
    sum_{Z} y = p/2 - |F|; check 0<y<1 and KKT.  p <= 12 keeps 3^p small.
    """
    p = len(adj)
    E = edges_from_adj(adj)
    total = Fraction(p, 2)
    best = None
    besty = None
    # vertices classified: 0 = free (Z), 1 = at one (F), 2 = at zero
    for cls in itertools.product((0, 1, 2), repeat=p):
        Z = [i for i in range(p) if cls[i] == 0]
        F = [i for i in range(p) if cls[i] == 1]
        if len(F) > total:
            continue
        z = len(Z)
        lam = None
        val = {}
        if z == 0:
            if len(F) != total:
                continue
        else:
            # solve A_ZZ y = lam 1, sum y = total - |F|
            A = [[Fraction(0)] * (z + 1) for _ in range(z + 1)]
            b = [Fraction(0)] * (z + 1)
            for r, i in enumerate(Z):
                for c, j in enumerate(Z):
                    if (adj[i] >> j) & 1:
                        A[r][c] = Fraction(1)
                A[r][z] = Fraction(-1)
                # gradient contribution of vertices fixed at 1: A_ZZ y + d_F = lam
                dF = sum(1 for j in F if (adj[i] >> j) & 1)
                b[r] = Fraction(-dF)
            for c in range(z):
                A[z][c] = Fraction(1)
            b[z] = total - len(F)
            sol = _solve_linear(A, b)
            if sol is None:
                continue
            yv = sol[:z]
            lam = sol[z]
            if any(not (Fraction(0) < v < Fraction(1)) for v in yv):
                continue
            val = dict(zip(Z, yv))
        for i in F:
            val[i] = Fraction(1)
        for i in range(p):
            if cls[i] == 2:
                val[i] = Fraction(0)
        cand = sum(val[i] * val[j] for i, j in E)
        # KKT check (only meaningful when lam is defined, i.e. Z non-empty)
        if lam is not None:
            ok = True
            for i in range(p):
                gi = sum(val[j] for j in range(p) if (adj[i] >> j) & 1)
                # min: y=0 => grad >= lam; y=1 => grad <= lam; free => grad == lam
                if cls[i] == 0 and gi != lam:
                    ok = False
                    break
                if cls[i] == 2 and gi < lam:
                    ok = False
                    break
                if cls[i] == 1 and gi > lam:
                    ok = False
                    break
            if not ok:
                continue
        if best is None or cand < best:
            best = cand
            besty = {i: val[i] for i in range(p)}
    return best, besty


def _solve_linear(A, b):
    n = len(A)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = None
        for r in range(col, n):
            if M[r][col] != 0:
                piv = r
                break
        if piv is None:
            return None
        M[col], M[piv] = M[piv], M[col]
        pv = M[col][col]
        M[col] = [v / pv for v in M[col]]
        for r in range(n):
            if r != col and M[r][col] != 0:
                f = M[r][col]
                M[r] = [a - f * b2 for a, b2 in zip(M[r], M[col])]
    return [M[i][n] for i in range(n)]


# ------------------------------------------------------------- reporting

def report(name, adj, exact=True):
    p = len(adj)
    if not is_triangle_free(adj):
        print(f"{name}: NOT triangle-free, skipped")
        return None
    num, y = phi_numeric(adj)
    line = f"{name}: p={p} m={len(edges_from_adj(adj))} phi~={num:.6f} phi/p^2~={num/p**2:.6f} (1/50={1/50})"
    if exact and p <= 11:
        ex, ey = phi_exact(adj)
        line += f" | exact phi={ex} ({float(ex):.6f}) ratio={float(ex)/p**2:.6f}"
        if ey:
            line += f" at {[str(ey[i]) for i in range(p)]}"
    print(line)
    return num / p ** 2


if __name__ == "__main__":
    # C5
    C5 = adj_from_edges(5, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)])
    # Petersen = Kneser K(5,2)
    pet_v = list(itertools.combinations(range(5), 2))
    pet_e = [(i, j) for i in range(10) for j in range(i + 1, 10)
             if not (set(pet_v[i]) & set(pet_v[j]))]
    PET = adj_from_edges(10, pet_e)
    # Clebsch graph: 16 vertices, fold of 5-cube; triangle-free 5-regular.
    # Construct: vertices = Z_2^4, edges between x,y iff y-x in {1000,0100,0010,0001,1111} (folded cube)
    cl_edges = []
    for x in range(16):
        for y in range(x + 1, 16):
            d = x ^ y
            if d in (1, 2, 4, 8, 15):
                cl_edges.append((x, y))
    CLE = adj_from_edges(16, cl_edges)
    # Grötzsch graph = Mycielski(C5)
    def mycielski(adj):
        p = len(adj)
        edges = [(u, v) for u, v in edges_from_adj(adj)]
        dup = p
        apex = 2 * p
        for v in range(p):
            for u in range(p):
                if (adj[v] >> u) & 1:
                    edges.append((v + dup, u))
            edges.append((v + dup, apex))
        return adj_from_edges(2 * p + 1, edges)
    GRO = mycielski(C5)
    # C7
    C7 = adj_from_edges(7, [(i, (i + 1) % 7) for i in range(7)])
    # Mobius-Kantor 16-vertex 3-regular triangle-free
    # (generalized Petersen G(8,3): outer C8, inner C8 step 3, spokes)
    mk_edges = [(i, (i + 1) % 8) for i in range(8)] + [(8 + i, 8 + (i + 3) % 8) for i in range(8)] + [(i, 8 + i) for i in range(8)]
    MK = adj_from_edges(16, mk_edges)
    # 8-cycle with chords: the 4-dimensional cube Q4 (bipartite)
    Q4 = adj_from_edges(16, [(x, x ^ (1 << b)) for x in range(16) for b in range(4) if x < (x ^ (1 << b))])
    for name, adj in [("C5", C5), ("C7", C7), ("Petersen", PET), ("Grotzsch", GRO),
                      ("Clebsch", CLE), ("Mobius-Kantor G(8,3)", MK), ("Q4", Q4)]:
        report(name, adj)
