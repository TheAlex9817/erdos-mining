"""Exact arithmetic helpers: fractions only, no third-party packages.

Matrices are lists of rows of Fraction.
Polynomials are lists of Fraction coefficients, lowest degree first.
"""

from fractions import Fraction


def frac(x):
    return x if isinstance(x, Fraction) else Fraction(x)


# ----------------------------------------------------------------- matrices

def mat_zero(n, m):
    return [[Fraction(0)] * m for _ in range(n)]


def mat_identity(n):
    M = mat_zero(n, n)
    for i in range(n):
        M[i][i] = Fraction(1)
    return M


def mat_add(A, B):
    return [[a + b for a, b in zip(ra, rb)] for ra, rb in zip(A, B)]


def mat_sub(A, B):
    return [[a - b for a, b in zip(ra, rb)] for ra, rb in zip(A, B)]


def mat_scale(A, c):
    c = frac(c)
    return [[c * a for a in row] for row in A]


def mat_mul(A, B):
    n, m, p = len(A), len(B), len(B[0])
    C = mat_zero(n, p)
    for i in range(n):
        for t in range(m):
            a = A[i][t]
            if a:
                for j in range(p):
                    C[i][j] += a * B[t][j]
    return C


def mat_transpose(A):
    return [list(row) for row in zip(*A)]


def mat_rank(A):
    A = [row[:] for row in A]
    n, m = len(A), len(A[0])
    r = 0
    for c in range(m):
        piv = None
        for i in range(r, n):
            if A[i][c]:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        inv = A[r][c]
        for i in range(n):
            if i != r and A[i][c]:
                f = A[i][c] / inv
                A[i] = [x - f * y for x, y in zip(A[i], A[r])]
        r += 1
    return r


def mat_det(A):
    A = [row[:] for row in A]
    n = len(A)
    det = Fraction(1)
    for c in range(n):
        piv = None
        for i in range(c, n):
            if A[i][c]:
                piv = i
                break
        if piv is None:
            return Fraction(0)
        if piv != c:
            A[c], A[piv] = A[piv], A[c]
            det = -det
        det *= A[c][c]
        inv = A[c][c]
        for i in range(c + 1, n):
            if A[i][c]:
                f = A[i][c] / inv
                A[i] = [x - f * y for x, y in zip(A[i], A[c])]
    return det


def mat_charpoly(A):
    """det(x I - A) by Faddeev-LeVerrier, lowest degree coefficient first."""
    n = len(A)
    B = mat_identity(n)
    coeffs = [Fraction(1)]
    for k in range(1, n + 1):
        AB = mat_mul(A, B)
        c = -sum(AB[i][i] for i in range(n)) / k
        coeffs.append(c)
        B = mat_add(AB, mat_scale(mat_identity(n), c))
    return list(reversed(coeffs))


def det_int(A):
    """Exact determinant of an integer matrix by Bareiss elimination."""
    A = [row[:] for row in A]
    n = len(A)
    sign = 1
    prev = 1
    for k in range(n - 1):
        if A[k][k] == 0:
            for i in range(k + 1, n):
                if A[i][k]:
                    A[k], A[i] = A[i], A[k]
                    sign = -sign
                    break
            else:
                return 0
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                A[i][j] = (A[i][j] * A[k][k] - A[i][k] * A[k][j]) // prev
        prev = A[k][k]
        for i in range(k + 1, n):
            A[i][k] = 0
    return sign * A[n - 1][n - 1]


def interpolate(vals):
    """Coefficients (lowest degree first) of the polynomial of degree
    < len(vals) that takes vals[i] at x = i (Newton forward form)."""
    d = len(vals) - 1
    diffs = [frac(v) for v in vals]
    newton = []
    for _ in range(d + 1):
        newton.append(diffs[0])
        diffs = [diffs[i + 1] - diffs[i] for i in range(len(diffs) - 1)]
    poly = [Fraction(0)]
    binom = [Fraction(1)]
    for j in range(d + 1):
        if newton[j]:
            poly = poly_add(poly, [newton[j] * c for c in binom])
        binom = poly_mul(binom, [Fraction(-j), Fraction(1)])
        binom = [c / (j + 1) for c in binom]
    return poly_trim(poly)


def centering(n):
    P = mat_identity(n)
    for i in range(n):
        for j in range(n):
            P[i][j] -= Fraction(1, n)
    return P


def edm_gram(M):
    """Schoenberg Gram matrix -P M P / 2 of a symmetric zero-diagonal M."""
    n = len(M)
    P = centering(n)
    return mat_scale(mat_mul(P, mat_mul(M, P)), Fraction(-1, 2))


def is_psd(A):
    """Exact PSD test for a symmetric rational matrix.

    Uses: symmetric matrices have real eigenvalues, so A is PSD iff its
    characteristic polynomial has no real root < 0 (Sturm count).
    """
    chi = mat_charpoly(A)
    if len(chi) == 1:
        return chi[0] >= 0
    B = root_bound(chi)
    cnt = root_count(chi, -B - 1, Fraction(0))
    if poly_eval(chi, Fraction(0)) == 0:  # (a,b] includes b: do not count 0
        cnt -= 1
    return cnt == 0


def is_planar_edm(M, max_rank=2):
    """Schoenberg: M is the squared-distance matrix of points in R^2
    iff -P M P / 2 is positive semidefinite of rank at most 2."""
    G = edm_gram(M)
    return mat_rank(G) <= max_rank and is_psd(G)


# -------------------------------------------------------------- polynomials

def poly_trim(p):
    p = [frac(c) for c in p]
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    return p


def poly_is_zero(p):
    return all(c == 0 for c in p)


def poly_add(p, q):
    n = max(len(p), len(q))
    out = [Fraction(0)] * n
    for i, c in enumerate(p):
        out[i] += c
    for i, c in enumerate(q):
        out[i] += c
    return poly_trim(out)


def poly_sub(p, q):
    return poly_add(p, [-c for c in q])


def poly_mul(p, q):
    if poly_is_zero(p) or poly_is_zero(q):
        return [Fraction(0)]
    out = [Fraction(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        if a:
            for j, b in enumerate(q):
                out[i + j] += a * b
    return poly_trim(out)


def poly_divmod(p, q):
    p, q = poly_trim(p), poly_trim(q)
    assert not poly_is_zero(q)
    if poly_is_zero(p) or len(p) < len(q):
        return [Fraction(0)], p
    rem = p[:]
    quot = [Fraction(0)] * (len(p) - len(q) + 1)
    lead = q[-1]
    for i in range(len(p) - len(q), -1, -1):
        c = rem[i + len(q) - 1] / lead
        if c:
            quot[i] = c
            for j, b in enumerate(q):
                rem[i + j] -= c * b
    return poly_trim(quot), poly_trim(rem)


def poly_gcd(p, q):
    p, q = poly_trim(p), poly_trim(q)
    while not poly_is_zero(q):
        _, r = poly_divmod(p, q)
        p, q = q, r
    if poly_is_zero(p):
        return [Fraction(0)]
    return [c / p[-1] for c in p]


def poly_derivative(p):
    if len(p) <= 1:
        return [Fraction(0)]
    return poly_trim([i * p[i] for i in range(1, len(p))])


def poly_eval(p, x):
    x = frac(x)
    acc = Fraction(0)
    for c in reversed(p):
        acc = acc * x + c
    return acc


def poly_squarefree(p):
    p = poly_trim(p)
    if len(p) <= 1:
        return p
    g = poly_gcd(p, poly_derivative(p))
    q, _ = poly_divmod(p, g)
    return q


def sturm_sequence(p):
    seq = [poly_squarefree(p), poly_derivative(poly_squarefree(p))]
    while not poly_is_zero(seq[-1]):
        _, r = poly_divmod(seq[-2], seq[-1])
        if poly_is_zero(r):
            break
        seq.append([-c for c in r])
    if seq and poly_is_zero(seq[-1]):
        seq.pop()
    return seq


def _sign(x):
    return (x > 0) - (x < 0)


def variations(seq, x):
    s = [_sign(poly_eval(p, x)) for p in seq]
    s = [v for v in s if v != 0]
    return sum(1 for a, b in zip(s, s[1:]) if a != b)


def root_count(p, a, b):
    """Number of distinct real roots of p in the interval (a, b]."""
    p = poly_squarefree(p)
    if poly_is_zero(p):
        raise ValueError("zero polynomial")
    seq = sturm_sequence(p)
    return variations(seq, a) - variations(seq, b)


def root_bound(p):
    p = poly_trim(p)
    lc = abs(p[-1])
    m = max((abs(c) / lc for c in p[:-1]), default=Fraction(0))
    return 1 + m


def isolate_roots(p):
    """Disjoint rational intervals, sorted, each with exactly one real root."""
    p = poly_squarefree(p)
    if poly_is_zero(p):
        return []
    B = root_bound(p)
    todo = [(-B, B)]
    out = []
    while todo:
        a, b = todo.pop()
        cnt = root_count(p, a, b)
        if cnt == 0:
            continue
        if cnt == 1:
            out.append((a, b))
            continue
        mid = (a + b) / 2
        while poly_eval(p, mid) == 0:  # keep interval endpoints root-free
            mid = (mid + b) / 2
        todo.append((a, mid))
        todo.append((mid, b))
    out.sort()
    return out


def refine_away(p, g, a, b):
    """Shrink interval (a, b) isolating one root of g until it contains no
    root of p.  Requires that the root of g is not a root of p."""
    for _ in range(400):
        if root_count(p, a, b) == 0:
            return a, b
        mid = (a + b) / 2
        if root_count(g, a, mid) == 1:
            b = mid
        else:
            a = mid
    raise RuntimeError("refine_away did not separate the roots")


def sign_at_root(p, g, a, b):
    """Sign of p at the root of g isolated by (a, b) (or 0).
    Requires that (a, b) contains exactly one root of g."""
    h = poly_gcd(p, g)
    if not (len(h) == 1 and h[0] == 0):
        if root_count(h, a, b) > 0:
            return 0
    a2, b2 = refine_away(p, g, a, b)
    return _sign(poly_eval(p, (a2 + b2) / 2))
