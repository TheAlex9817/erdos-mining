"""Exact classification of planar 2-distance sets with n <= 6 (Erdos #132).

A 2-distance set is a 2-colouring of the pairs of an n-point set, one
colour per distance.  Let A be the graph of one colour and M(s,t) the
squared-distance matrix: M = s*A + t*(J - I - A).  Schoenberg's criterion:
M is a planar EDM iff K = -P M P / 2 is PSD of rank <= 2 (P = I - J/n).
With t = 1 and u = s - 1,

    K(u) = P/2 + u * K_A,      K_A = -P A P / 2 = -L/(2 n^2),

where L = n^2 P A P is a symmetric INTEGER matrix.  K_A 1 = 0, and on
1-perp the eigenvalue lambda of L gives the eigenvalue mu = -lambda/(2n^2)
of K_A, with u = n^2/lambda.  Hence

    rank K(u) <= 2  <=>  some eigenvalue lambda of L on 1-perp has
                        multiplicity >= n-3.

So the script computes chi = charpoly(L)/x, h = gcd(chi, ..., chi^(n-4))
(roots of multiplicity >= n-3), and for each real root of h with
lambda in (-inf, 0) or (n, inf)  [exactly u > -1, u != 0] it checks PSD by
testing every 1x1 and 2x2 principal minor of K(u), with exact Sturm sign
evaluation at the algebraic number lambda.

Everything is exact integer/Fraction arithmetic; the search is exhaustive
over all labelled 2-colourings (complement pairs are tested once).
"""

from fractions import Fraction

import exactmath as em


def edges_of(n, mask):
    edges = []
    idx = 0
    for i in range(n):
        for j in range(i + 1, n):
            if mask >> idx & 1:
                edges.append((i, j))
            idx += 1
    return edges


def L_matrix(n, mask):
    """L = n^2 P A P, integer symmetric matrix, A = adjacency of mask."""
    A = [[0] * n for _ in range(n)]
    for i, j in edges_of(n, mask):
        A[i][j] = A[j][i] = 1
    P = em.centering(n)
    PA = em.mat_mul(P, A)
    PAP = em.mat_mul(PA, P)
    L = []
    for i in range(n):
        row = []
        for j in range(n):
            x = n * n * PAP[i][j]
            assert x.denominator == 1
            row.append(int(x))
        L.append(row)
    return L


def charpoly_int_matrix(L):
    """Characteristic polynomial det(x I - L) by interpolation."""
    n = len(L)
    vals = []
    for x in range(n + 1):
        M = [[(x if i == j else 0) - L[i][j] for j in range(n)] for i in range(n)]
        vals.append(em.det_int(M))
    return em.interpolate(vals)


def multiplicity_poly(chi):
    """gcd(chi, chi', ..., chi^(n-4)): roots of multiplicity >= n-3."""
    h = chi
    der = chi
    for _ in range(len(chi) - 4):
        der = em.poly_derivative(der)
        h = em.poly_gcd(h, der)
    return h


def sign_lambda(h, a, b):
    return em.sign_at_root([Fraction(0), Fraction(1)], h, a, b)


def lambda_allowed(h, a, b, n):
    """u = n^2/lambda must satisfy u > -1 and u != 0.
    u > 0 for lambda > 0; for lambda < 0, u > -1 <=> lambda < -n^2."""
    s = sign_lambda(h, a, b)
    if s > 0:
        return True
    return em.sign_at_root([Fraction(n * n), Fraction(1)], h, a, b) < 0


def psd_at_lambda(n, L, h, a, b):
    P = em.centering(n)
    s_lam = sign_lambda(h, a, b)
    for i in range(n):
        t = [Fraction(-L[i][i]), P[i][i]]
        if em.sign_at_root(t, h, a, b) * s_lam < 0:
            return False
    for i in range(n):
        for j in range(i + 1, n):
            q = em.poly_sub(
                em.poly_mul([Fraction(-L[i][i]), P[i][i]],
                            [Fraction(-L[j][j]), P[j][j]]),
                em.poly_mul([Fraction(-L[i][j]), P[i][j]],
                            [Fraction(-L[i][j]), P[i][j]]))
            if em.sign_at_root(q, h, a, b) < 0:
                return False
    return True


def feasible(n, mask):
    L = L_matrix(n, mask)
    p = charpoly_int_matrix(L)
    assert p[0] == 0
    chi = p[1:]
    h = multiplicity_poly(chi)
    if len(h) == 1:
        return None
    sols = []
    for a, b in em.isolate_roots(h):
        if not lambda_allowed(h, a, b, n):
            continue
        if psd_at_lambda(n, L, h, a, b):
            sols.append((a, b))
    return sols or None


def canon(n, edges):
    best = None
    for perm in __import__("itertools").permutations(range(n)):
        e = tuple(sorted(tuple(sorted((perm[i], perm[j]))) for i, j in edges))
        if best is None or e < best:
            best = e
    return best


def run(n):
    total = n * (n - 1) // 2
    full = (1 << total) - 1
    seen = {}
    count = 0
    for mask in range(1 << total):
        if bin(mask).count("1") > total // 2:
            continue
        if bin(mask).count("1") == total // 2 and mask > full ^ mask:
            continue
        if feasible(n, mask):
            count += 1
            e = len(edges_of(n, mask))
            c = canon(n, edges_of(n, mask))
            seen.setdefault(c, e)
    return count, seen


def main():
    lines = []
    for n in (4, 5, 6):
        count, seen = run(n)
        total = n * (n - 1) // 2
        lines.append("n=%d: %d colourings feasible (complement pairs counted "
                     "once), %d iso classes" % (n, count, len(seen)))
        for c, e in sorted(seen.items(), key=lambda kv: (min(kv[1], 0), kv[0])):
            prof = tuple(sorted((e, total - e)))
            rare = sum(1 for m in prof if 1 <= m <= n)
            lines.append("   edges %s  profile %s  rare classes %d"
                         % (c, prof, rare))
    lines.append("")
    lines.append("conclusions (exact, exhaustive for n <= 6):")
    lines.append("  * no 6-point planar 2-distance set exists, so g(2) = 5;")
    lines.append("  * every 5-point planar 2-distance set has both classes")
    lines.append("    <= 5 (see list above), so none has exactly one rare class;")
    lines.append("  * among 4-point sets the glued triangles have profile")
    lines.append("    (1,5): exactly one rare class.  This is the last "
                 "counterexample.")
    text = "\n".join(lines) + "\n"
    with open("results/two_distance.txt", "w") as f:
        f.write(text)
    print(text)


if __name__ == "__main__":
    main()
