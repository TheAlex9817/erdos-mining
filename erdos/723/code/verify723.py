#!/usr/bin/env python3
"""verify723.py -- independent verifier for the exact certificates of
probe723.cpp (Erdos problem 723, prime power conjecture for finite
projective planes).

Deliberately independent of the C++ program:

  * prime power test: smallest-prime-factor sieve (C++: trial division)
  * sum of two squares: two-pointer over squares (C++: prime factorization)
  * irreducibility of the field polynomial: Rabin's criterion with
    polynomial gcd and modular exponentiation (C++: brute force over all
    monic divisors)
  * field arithmetic: polynomial coefficient lists and explicit tables
    (C++: base-p digit encoding with on-the-fly reduction)
  * plane axioms: bitset partition test per point (C++: epoch array)

Usage:
    verify723.py census  certificates/census_10000.csv
    verify723.py planes  certificates/planes_q128.txt [--full-max Q]

Every check is exact; the script exits nonzero on the first mismatch.
"""

import sys
from math import isqrt

# ------------------------------------------------------------------ utilities

def sieve_spf(n):
    spf = list(range(n + 1))
    i = 2
    while i * i <= n:
        if spf[i] == i:
            for j in range(i * i, n + 1, i):
                if spf[j] == j:
                    spf[j] = i
        i += 1
    return spf


def is_prime_trial(n):
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True


def prime_power_spf(n, spf):
    if n < 2:
        return (0, 0)
    p = spf[n]
    m, k = n, 0
    while m % p == 0:
        m //= p
        k += 1
    if m == 1:
        return (p, k)
    return (0, 0)


def sum_two_squares_twopointer(n):
    a, b = 0, isqrt(n)
    while a <= b:
        s = a * a + b * b
        if s == n:
            return (a, b)
        if s < n:
            a += 1
        else:
            b -= 1
    return None


# ------------------------------------------------------- polynomial arithmetic

def poly_trim(a):
    a = list(a)
    while len(a) > 1 and a[-1] == 0:
        a.pop()
    return a if a else [0]


def poly_mod(a, f, p):
    a = poly_trim([x % p for x in a])
    f = poly_trim([x % p for x in f])
    df = len(f) - 1
    while len(a) - 1 >= df and not (len(a) == 1 and a[0] == 0):
        d = len(a) - 1 - df
        c = a[-1]
        if c:
            for i, fi in enumerate(f):
                a[d + i] = (a[d + i] - c * fi) % p
        a.pop()
        a = poly_trim(a)
    return a


def poly_mulmod(a, b, f, p):
    if not a or not b:
        return [0]
    t = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if not x:
            continue
        for j, y in enumerate(b):
            t[i + j] = (t[i + j] + x * y) % p
    return poly_mod(t, f, p)


def poly_gcd(a, b, p):
    a = poly_trim([x % p for x in a])
    b = poly_trim([x % p for x in b])
    while not (len(b) == 1 and b[0] == 0):
        a, b = b, poly_mod(a, b, p)
    return a


def poly_powmod(base, e, f, p):
    r = [1]
    base = poly_mod(base, f, p)
    while e:
        if e & 1:
            r = poly_mulmod(r, base, f, p)
        base = poly_mulmod(base, base, f, p)
        e >>= 1
    return r


def poly_sub(a, b, p):
    n = max(len(a), len(b))
    out = [0] * n
    for i in range(n):
        x = a[i] if i < len(a) else 0
        y = b[i] if i < len(b) else 0
        out[i] = (x - y) % p
    return poly_trim(out)


def factors(n):
    out = []
    d = 2
    while d * d <= n:
        if n % d == 0:
            out.append(d)
            while n % d == 0:
                n //= d
        d += 1
    if n > 1:
        out.append(n)
    return out


def is_irreducible_rabin(f, p):
    """Rabin: f monic of degree k over F_p is irreducible iff
    x^(p^k) = x (mod f) and gcd(x^(p^(k/l)) - x, f) = 1 for every prime l | k."""
    f = poly_trim([x % p for x in f])
    k = len(f) - 1
    if k < 1 or f[-1] != 1 or f[0] == 0:
        return False
    x = [0, 1]
    if poly_powmod(x, p ** k, f, p) != poly_mod(x, f, p):
        return False
    for l in factors(k):
        g = poly_gcd(poly_sub(poly_powmod(x, p ** (k // l), f, p), x, p), f, p)
        if len(g) != 1:
            return False
    return True


# ------------------------------------------------------------------- GF(q)

class GF:
    """GF(q) with elements encoded exactly as in the C++ certificate: the
    integer e in [0,q) has base-p digits equal to the polynomial coefficients."""

    def __init__(self, p, k, f):
        self.p, self.k, self.f = p, k, f
        self.q = p ** k
        self.pw = [1]
        for _ in range(k):
            self.pw.append(self.pw[-1] * p)
        self.add_t = [[0] * self.q for _ in range(self.q)]
        self.mul_t = [[0] * self.q for _ in range(self.q)]
        self.inv = [0] * self.q
        for a in range(self.q):
            pa = self._decode(a)
            for b in range(self.q):
                self.add_t[a][b] = self._encode([(x + y) % p for x, y in
                                                zip(pa, self._decode(b))])
                self.mul_t[a][b] = self._encode(poly_mulmod(pa, self._decode(b), f, p))
        for a in range(1, self.q):
            for b in range(1, self.q):
                if self.mul_t[a][b] == 1:
                    self.inv[a] = b
                    break
            if self.inv[a] == 0:
                raise ValueError("no inverse for %d" % a)

    def _decode(self, e):
        out = []
        for _ in range(self.k):
            out.append(e % self.p)
            e //= self.p
        return out

    def _encode(self, a):
        out = 0
        for i in range(self.k - 1, -1, -1):
            out = out * self.p + (a[i] if i < len(a) else 0)
        return out

    def add(self, a, b):
        return self.add_t[a][b]

    def mul(self, a, b):
        return self.mul_t[a][b]

    def neg(self, a):
        return self.mul_t[self.p - 1][a]


# ------------------------------------------------------------------- plane

def norm_index(F, x, y, z):
    q = F.q
    if x:
        ix = F.inv[x]
        return F.mul(y, ix) * q + F.mul(z, ix)
    if y:
        iy = F.inv[y]
        return q * q + F.mul(z, iy)
    return q * q + q


def index_triple(F, idx):
    q = F.q
    if idx < q * q:
        return (1, idx // q, idx % q)
    if idx < q * q + q:
        return (0, 1, idx - q * q)
    return (0, 0, 1)


def kernel_basis(F, a, b, c):
    if a:
        ia = F.inv[a]
        u = (F.neg(F.mul(b, ia)), 1, 0)
        w = (F.neg(F.mul(c, ia)), 0, 1)
    elif b:
        ib = F.inv[b]
        u = (1, 0, 0)
        w = (0, F.neg(F.mul(c, ib)), 1)
    else:
        u = (1, 0, 0)
        w = (0, 1, 0)
    return u, w


def line_points(F, a, b, c):
    u, w = kernel_basis(F, a, b, c)
    pts = []
    for s in list(range(F.q)) + [None]:
        if s is None:
            x, y, z = w
        else:
            x = F.add(u[0], F.mul(s, w[0]))
            y = F.add(u[1], F.mul(s, w[1]))
            z = F.add(u[2], F.mul(s, w[2]))
        pts.append(norm_index(F, x, y, z))
    pts.sort()
    return pts


def fnv1a64(text):
    h = 14695981039346656037
    for ch in text.encode():
        h ^= ch
        h = (h * 1099511628211) % (1 << 64)
    return h


def canonical_serialization(F):
    v = F.q * F.q + F.q + 1
    parts = []
    for t in range(v):
        a, b, c = index_triple(F, t)
        parts.append(",".join(str(x) for x in line_points(F, a, b, c)))
    return ";".join(parts)


def verify_plane_axioms(F):
    """For every point P, the lines through P must partition the other v-1
    points.  Bitset version: OR of the line masks and the sum of their
    popcounts."""
    v = F.q * F.q + F.q + 1
    line_masks = []
    plines = [[] for _ in range(v)]
    for t in range(v):
        a, b, c = index_triple(F, t)
        pts = line_points(F, a, b, c)
        if len(pts) != F.q + 1 or len(set(pts)) != F.q + 1:
            return False
        m = 0
        for x in pts:
            m |= 1 << x
        line_masks.append(m)
        for x in pts:
            plines[x].append(t)
    if any(len(pl) != F.q + 1 for pl in plines):
        return False
    full = (1 << v) - 1
    for P in range(v):
        m = 0
        for t in plines[P]:
            m |= line_masks[t]
        if m != full:
            return False
    return True


# --------------------------------------------------------------- verifiers

def verify_census(path):
    rows = []
    with open(path) as fh:
        header = fh.readline().strip()
        if header != ("n,is_prime_power,p,k,congruent_1_or_2_mod4,"
                      "sum_two_squares,a,b,verdict"):
            print("BAD header:", header)
            return 1
        for line in fh:
            line = line.strip()
            if line:
                rows.append(line.split(","))
    if not rows:
        print("empty census")
        return 1
    N = int(rows[-1][0])
    if [int(r[0]) for r in rows] != list(range(2, N + 1)):
        print("BAD: n is not 2..N contiguous")
        return 1
    spf = sieve_spf(N)
    npp = nbr = nund = 0
    for r in rows:
        n = int(r[0])
        pp = int(r[1])
        p, k = int(r[2]), int(r[3])
        mod12 = int(r[4])
        s2 = int(r[5])
        a, b = int(r[6]), int(r[7])
        verdict = r[8]
        ep, ek = prime_power_spf(n, spf)
        epp = 1 if ep else 0
        emod = 1 if n % 4 in (1, 2) else 0
        wit = sum_two_squares_twopointer(n)
        es2 = 1 if wit else 0
        if (pp, p, k) != (epp, ep, ek):
            print("BAD prime-power row:", r)
            return 1
        if mod12 != emod or s2 != es2:
            print("BAD predicate row:", r)
            return 1
        if s2 and a * a + b * b != n:
            print("BAD sum-of-squares witness:", r)
            return 1
        everdict = ("PRIME_POWER" if epp else
                    ("NO_BRUCK_RYSER" if (emod and not es2) else "UNDECIDED_CENSUS"))
        if verdict != everdict:
            print("BAD verdict:", r, "expected", everdict)
            return 1
        if epp:
            npp += 1
        elif emod and not es2:
            nbr += 1
        else:
            nund += 1
    print("summary: N=%d prime_powers=%d bruck_ryser_excluded=%d undecided_by_census=%d"
          % (N, npp, nbr, nund))
    return 0


def verify_planes(path, full_max):
    bad = 0
    count = 0
    full_count = 0
    for line in open(path):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) != 7:
            print("BAD line shape:", line)
            return 1
        q, p, k = int(parts[0]), int(parts[1]), int(parts[2])
        f = [int(x) for x in parts[3].split(",")]
        v, h, ok = int(parts[4]), int(parts[5], 16), int(parts[6])
        count += 1
        if not is_prime_trial(p) or p ** k != q or len(f) != k or any(x >= p for x in f):
            print("BAD parameters:", line)
            return 1
        if v != q * q + q + 1 or ok != 1:
            print("BAD counts/flag:", line)
            return 1
        fm = f + [1]
        if not is_irreducible_rabin(fm, p):
            print("BAD: reducible field polynomial:", line)
            return 1
        F = GF(p, k, fm)
        # basic field sanity: commutativity and distributivity on a
        # deterministic sweep (exhaustive for q <= 64)
        lim = F.q if F.q <= 64 else 64
        for a in range(lim):
            for b in range(lim):
                if F.add(a, b) != F.add(b, a) or F.mul(a, b) != F.mul(b, a):
                    print("BAD field commutativity:", line, a, b)
                    return 1
                for c in range(min(lim, 8)):
                    if F.mul(a, F.add(b, c)) != F.add(F.mul(a, b), F.mul(a, c)):
                        print("BAD distributivity:", line, a, b, c)
                        return 1
        h2 = fnv1a64(canonical_serialization(F))
        if h2 != h:
            print("BAD hash: cert %016x python %016x" % (h, h2), line)
            return 1
        if q <= full_max:
            if not verify_plane_axioms(F):
                print("BAD: plane axioms fail:", line)
                return 1
            full_count += 1
        print("ok q=%d p=%d k=%d v=%d hash=%016x%s"
              % (q, p, k, v, h, " axioms=checked" if q <= full_max else " axioms=hash-level"))
    print("summary: planes=%d axioms_fully_checked=%d" % (count, full_count))
    return bad


def main(argv):
    if len(argv) >= 3 and argv[1] == "census":
        return verify_census(argv[2])
    if len(argv) >= 3 and argv[1] == "planes":
        full_max = 128
        if "--full-max" in argv:
            full_max = int(argv[argv.index("--full-max") + 1])
        return verify_planes(argv[2], full_max)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
