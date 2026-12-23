// probe723.cpp -- exact finite probes for Erdos problem 723:
// "If there is a finite projective plane of order n, must n be a prime power?"
//
// Two subcommands, both exact (no heuristics, no randomness, no external
// libraries):
//
//   census N     For every 2 <= n <= N: decide whether n is a prime power
//                (with witness p,k), whether the Bruck-Ryser necessary
//                condition applies (n = 1 or 2 mod 4) and, if so, whether n
//                is a sum of two squares (with witness a,b).  Prints one CSV
//                row per n and a summary on stderr.
//
//   planes QMAX  For every prime power q <= QMAX: build the Desarguesian
//                projective plane PG(2,q) from GF(q) (explicit monic
//                irreducible polynomial, found deterministically), verify the
//                projective-plane axioms exactly by brute force over every
//                point, and print a certificate line
//                    q p k f_0,...,f_{k-1} v fnv1a64 axiom_ok
//                where f = x^k + f_0 + f_1 x + ... + f_{k-1} x^{k-1} is the
//                field polynomial, v = q^2+q+1, the hash is FNV-1a-64 of the
//                canonical line serialization (see plane_hash below) and
//                axiom_ok is 1 only if every axiom check passed.
//
// Independent re-implementation and verification: verify723.py.

#include <cstdio>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <vector>
#include <string>
#include <algorithm>
#include <utility>

using u64 = std::uint64_t;

// ---------------------------------------------------------------- number theory

static bool is_prime(u64 n) {
    if (n < 2) return false;
    if (n % 2 == 0) return n == 2;
    for (u64 d = 3; d * d <= n; d += 2)
        if (n % d == 0) return false;
    return true;
}

// Returns (p,k) with n = p^k if n is a prime power, else (0,0).
static std::pair<u64, int> prime_power(u64 n) {
    if (n < 2) return {0, 0};
    for (u64 p = 2; p * p <= n; ++p) {
        if (n % p) continue;
        u64 m = n;
        int k = 0;
        while (m % p == 0) { m /= p; ++k; }
        if (m == 1 && is_prime(p)) return {p, k};
        return {0, 0};
    }
    return is_prime(n) ? std::make_pair(n, 1) : std::make_pair(u64(0), 0);
}

// Exact decision "n = a^2 + b^2?" via prime factorization (a prime = 3 mod 4
// must occur with even exponent), plus a deterministic witness search.
static bool sum_two_squares(u64 n, u64 &a, u64 &b) {
    u64 m = n;
    bool ok = true;
    for (u64 p = 2; p * p <= m; ++p) {
        if (m % p) continue;
        int e = 0;
        while (m % p == 0) { m /= p; ++e; }
        if (p % 4 == 3 && (e & 1)) ok = false;
    }
    if (m > 1 && m % 4 == 3) ok = false;
    if (!ok) return false;
    for (u64 x = 0; x * x <= n; ++x) {
        u64 r = n - x * x;
        u64 y = (u64)std::sqrt((long double)r);
        while (y * y < r) ++y;
        while (y * y > r) --y;
        if (y * y == r) { a = x; b = y; return true; }
    }
    return false; // unreachable when the factorization test says yes
}

// ---------------------------------------------------------------------- field

struct Field {
    u64 p = 0;
    int k = 0;
    u64 q = 0;
    std::vector<u64> f;   // f[i] = coefficient of x^i, f[k] = 1
    std::vector<u64> pw;  // pw[i] = p^i
    std::vector<u64> inv; // inv[a] = a^{-1} for a != 0

    u64 neg(u64 a) const { return mul(p - 1, a); } // (p-1) encodes -1

    u64 add(u64 a, u64 b) const {
        u64 res = 0;
        for (int i = 0; i < k; ++i) {
            u64 da = a % p, db = b % p;
            a /= p; b /= p;
            res += ((da + db) % p) * pw[i];
        }
        return res;
    }

    u64 mul(u64 a, u64 b) const {
        std::vector<long long> t(2 * k - 1, 0);
        for (int i = 0; i < k; ++i) {
            u64 ai = (a / pw[i]) % p;
            if (!ai) continue;
            for (int j = 0; j < k; ++j) {
                u64 bj = (b / pw[j]) % p;
                if (bj) t[i + j] += (long long)ai * (long long)bj;
            }
        }
        for (int i = 2 * k - 2; i >= k; --i) {
            long long c = t[i] % (long long)p;
            if (c < 0) c += (long long)p;
            if (!c) continue;
            for (int j = 0; j < k; ++j)
                t[i - k + j] -= c * (long long)f[j];
        }
        u64 res = 0;
        for (int i = 0; i < k; ++i) {
            long long c = t[i] % (long long)p;
            if (c < 0) c += (long long)p;
            res += (u64)c * pw[i];
        }
        return res;
    }

    u64 power(u64 a, u64 e) const {
        u64 r = 1;
        while (e) {
            if (e & 1) r = mul(r, a);
            a = mul(a, a);
            e >>= 1;
        }
        return r;
    }
};

// Is monic g (degree d) a divisor of f (degree k) over F_p?
static bool poly_divides(const std::vector<u64> &g, const std::vector<u64> &f,
                         u64 p, int k, int d) {
    std::vector<long long> r(k + 1);
    for (int i = 0; i <= k; ++i) r[i] = (long long)f[i];
    for (int i = k; i >= d; --i) {
        long long c = r[i] % (long long)p;
        if (c < 0) c += (long long)p;
        if (!c) continue;
        for (int j = 0; j <= d; ++j) {
            long long x = (r[i - d + j] - c * (long long)g[j]) % (long long)p;
            if (x < 0) x += (long long)p;
            r[i - d + j] = x;
        }
    }
    for (int i = 0; i < d; ++i)
        if (r[i] % (long long)p) return false;
    return true;
}

// First monic irreducible polynomial of degree k over F_p in the deterministic
// order given by the base-p encoding of the lower coefficients.  Exact brute
// force: a degree-k polynomial is irreducible iff it has no monic divisor of
// degree 1..floor(k/2).
static std::vector<u64> find_irreducible(u64 p, int k, const std::vector<u64> &pw) {
    u64 total = pw[k];
    for (u64 t = 0; t < total; ++t) {
        std::vector<u64> f(k + 1, 0);
        u64 tt = t;
        for (int i = 0; i < k; ++i) { f[i] = tt % p; tt /= p; }
        f[k] = 1;
        if (f[0] == 0) continue; // divisible by x
        bool reducible = false;
        for (int d = 1; d <= k / 2 && !reducible; ++d) {
            u64 lim = pw[d];
            for (u64 s = 0; s < lim && !reducible; ++s) {
                std::vector<u64> g(d + 1, 0);
                u64 ss = s;
                for (int i = 0; i < d; ++i) { g[i] = ss % p; ss /= p; }
                g[d] = 1;
                if (poly_divides(g, f, p, k, d)) reducible = true;
            }
        }
        if (!reducible) return f;
    }
    return {};
}

static Field make_field(u64 p, int k) {
    Field F;
    F.p = p; F.k = k;
    F.pw.assign(k + 1, 1);
    for (int i = 1; i <= k; ++i) F.pw[i] = F.pw[i - 1] * p;
    F.q = F.pw[k];
    F.f = find_irreducible(p, k, F.pw);
    F.inv.assign(F.q, 0);
    for (u64 a = 1; a < F.q; ++a) F.inv[a] = F.power(a, F.q - 2);
    return F;
}

// ---------------------------------------------------------------------- plane

// Canonical index of the 1-dimensional subspace spanned by (x,y,z) != 0.
static u64 norm_index(const Field &F, u64 x, u64 y, u64 z) {
    u64 q = F.q;
    if (x) {
        u64 ix = F.inv[x];
        return F.mul(y, ix) * q + F.mul(z, ix);
    }
    if (y) {
        u64 iy = F.inv[y];
        return q * q + F.mul(z, iy);
    }
    return q * q + q;
}

// Inverse of norm_index: canonical representative of a 1-dim subspace.
static void index_triple(const Field &F, u64 idx, u64 &x, u64 &y, u64 &z) {
    u64 q = F.q;
    if (idx < q * q) { x = 1; y = idx / q; z = idx % q; }
    else if (idx < q * q + q) { x = 0; y = 1; z = idx - q * q; }
    else { x = 0; y = 0; z = 1; }
}

static u64 det3(const Field &F,
                u64 ax, u64 ay, u64 az,
                u64 bx, u64 by, u64 bz,
                u64 cx, u64 cy, u64 cz) {
    // a . (b x c) in GF(q)
    u64 ux = F.add(F.mul(by, cz), F.neg(F.mul(bz, cy)));
    u64 uy = F.add(F.mul(bz, cx), F.neg(F.mul(bx, cz)));
    u64 uz = F.add(F.mul(bx, cy), F.neg(F.mul(by, cx)));
    return F.add(F.add(F.mul(ax, ux), F.mul(ay, uy)), F.mul(az, uz));
}

// A basis (u,w) of the kernel of the nonzero functional (a,b,c).
static void kernel_basis(const Field &F, u64 a, u64 b, u64 c,
                         u64 &ux, u64 &uy, u64 &uz, u64 &wx, u64 &wy, u64 &wz) {
    if (a) {
        u64 ia = F.inv[a];
        // x = -(b y + c z)/a
        ux = F.neg(F.mul(b, ia)); uy = 1; uz = 0;
        wx = F.neg(F.mul(c, ia)); wy = 0; wz = 1;
    } else if (b) {
        u64 ib = F.inv[b];
        // y = -c z / b
        ux = 1; uy = 0; uz = 0;
        wx = 0; wy = F.neg(F.mul(c, ib)); wz = 1;
    } else {
        ux = 1; uy = 0; uz = 0;
        wx = 0; wy = 1; wz = 0;
    }
}

// The q+1 points of the line kernel of (a,b,c), ascending.
static std::vector<u64> line_points(const Field &F, u64 a, u64 b, u64 c) {
    u64 ux, uy, uz, wx, wy, wz;
    kernel_basis(F, a, b, c, ux, uy, uz, wx, wy, wz);
    std::vector<u64> pts;
    pts.reserve(F.q + 1);
    for (u64 s = 0; s <= F.q; ++s) {
        u64 x, y, z;
        if (s < F.q) {
            x = F.add(ux, F.mul(s, wx));
            y = F.add(uy, F.mul(s, wy));
            z = F.add(uz, F.mul(s, wz));
        } else { x = wx; y = wy; z = wz; }
        pts.push_back(norm_index(F, x, y, z));
    }
    std::sort(pts.begin(), pts.end());
    return pts;
}

// Exact verification of the projective-plane axioms of PG(2,q).
// For every point P the q+1 lines through P must partition the other q^2+q
// points: walking all lines through P, every other point is marked exactly
// once (epoch array).
static bool verify_desarguesian(const Field &F) {
    const u64 q = F.q;
    const u64 v = q * q + q + 1;

    // quadrangle (1,0,0), (0,1,0), (0,0,1), (1,1,1): no three collinear
    {
        u64 pts[4][3] = {{1, 0, 0}, {0, 1, 0}, {0, 0, 1}, {1, 1, 1}};
        for (int i = 0; i < 4; ++i)
            for (int j = i + 1; j < 4; ++j)
                for (int l = j + 1; l < 4; ++l)
                    if (det3(F, pts[i][0], pts[i][1], pts[i][2],
                             pts[j][0], pts[j][1], pts[j][2],
                             pts[l][0], pts[l][1], pts[l][2]) == 0)
                        return false;
    }

    // all v lines and the point -> lines incidence
    std::vector<std::vector<int>> lines(v);
    std::vector<std::vector<int>> plines(v);
    for (u64 t = 0; t < v; ++t) {
        u64 a, b, c;
        index_triple(F, t, a, b, c);
        std::vector<u64> pts = line_points(F, a, b, c);
        if ((u64)pts.size() != q + 1) return false;
        if (std::adjacent_find(pts.begin(), pts.end()) != pts.end()) return false;
        lines[t].assign(pts.begin(), pts.end());
        for (int X : lines[t]) plines[X].push_back((int)t);
    }
    for (u64 P = 0; P < v; ++P) {
        if ((u64)plines[P].size() != q + 1) return false;
        std::sort(plines[P].begin(), plines[P].end());
        if (std::adjacent_find(plines[P].begin(), plines[P].end()) != plines[P].end())
            return false;
    }

    std::vector<int> mark(v, -1);
    for (u64 P = 0; P < v; ++P) {
        long long cnt = 0;
        for (int L : plines[P]) {
            for (int X : lines[L]) {
                if ((u64)X == P) continue;
                if (mark[X] == (int)P) return false; // pair covered twice
                mark[X] = (int)P;
                ++cnt;
            }
        }
        if (cnt != (long long)(v - 1)) return false; // point not covered
    }
    return true;
}

// FNV-1a-64 of the canonical line serialization: lines in increasing order of
// the canonical index of their functional, each line listing its point indices
// in increasing order, ',' inside a line and ';' between lines, no trailing
// separator.
static u64 plane_hash(const Field &F) {
    const u64 q = F.q;
    const u64 v = q * q + q + 1;
    u64 h = 14695981039346656037ULL; // FNV-1a 64-bit offset basis
    const u64 prime = 1099511628211ULL;
    auto feed = [&](const std::string &s) {
        for (unsigned char ch : s) { h ^= ch; h *= prime; }
    };
    for (u64 t = 0; t < v; ++t) {
        u64 a, b, c;
        index_triple(F, t, a, b, c);
        std::vector<u64> pts = line_points(F, a, b, c);
        std::sort(pts.begin(), pts.end());
        if (t) feed(";");
        for (size_t i = 0; i < pts.size(); ++i) {
            if (i) feed(",");
            feed(std::to_string(pts[i]));
        }
    }
    return h;
}

// ----------------------------------------------------------------- commands

static void cmd_census(u64 N) {
    std::printf("n,is_prime_power,p,k,congruent_1_or_2_mod4,sum_two_squares,a,b,verdict\n");
    u64 npp = 0, nbr = 0, nund = 0;
    for (u64 n = 2; n <= N; ++n) {
        auto pk = prime_power(n);
        bool pp = pk.first != 0;
        bool mod12 = (n % 4 == 1 || n % 4 == 2);
        u64 a = 0, b = 0;
        bool s2 = sum_two_squares(n, a, b);
        const char *verdict = pp ? "PRIME_POWER"
                              : (mod12 && !s2 ? "NO_BRUCK_RYSER" : "UNDECIDED_CENSUS");
        if (pp) ++npp;
        else if (mod12 && !s2) ++nbr;
        else ++nund;
        std::printf("%llu,%d,%llu,%d,%d,%d,%llu,%llu,%s\n",
                    (unsigned long long)n, pp ? 1 : 0,
                    (unsigned long long)pk.first, pk.second,
                    mod12 ? 1 : 0, s2 ? 1 : 0,
                    (unsigned long long)a, (unsigned long long)b, verdict);
    }
    std::fprintf(stderr,
                 "summary: N=%llu prime_powers=%llu bruck_ryser_excluded=%llu "
                 "undecided_by_census=%llu\n",
                 (unsigned long long)N, (unsigned long long)npp,
                 (unsigned long long)nbr, (unsigned long long)nund);
}

static void cmd_planes(u64 QMAX) {
    std::printf("# Desarguesian plane certificates for Erdos 723 (PARTIAL)\n");
    std::printf("# q p k f_0,...,f_{k-1} v fnv1a64 axiom_ok\n");
    for (u64 q = 2; q <= QMAX; ++q) {
        auto pk = prime_power(q);
        if (!pk.first) continue;
        Field F = make_field(pk.first, pk.second);
        if (F.q != q) {
            std::fprintf(stderr, "field construction failed for q=%llu\n",
                         (unsigned long long)q);
            std::exit(1);
        }
        u64 v = q * q + q + 1;
        std::printf("%llu %llu %d ", (unsigned long long)q,
                    (unsigned long long)pk.first, pk.second);
        for (int i = 0; i < pk.second; ++i)
            std::printf("%s%llu", i ? "," : "", (unsigned long long)F.f[i]);
        bool ok = verify_desarguesian(F);
        u64 h = plane_hash(F);
        std::printf(" %llu %016llx %d\n", (unsigned long long)v,
                    (unsigned long long)h, ok ? 1 : 0);
        std::fflush(stdout);
        if (!ok) {
            std::fprintf(stderr, "AXIOM CHECK FAILED for q=%llu\n",
                         (unsigned long long)q);
            std::exit(1);
        }
    }
    std::fprintf(stderr, "done: all prime powers q <= %llu verified\n",
                 (unsigned long long)QMAX);
}

int main(int argc, char **argv) {
    if (argc >= 3 && std::strcmp(argv[1], "census") == 0) {
        cmd_census(std::strtoull(argv[2], nullptr, 10));
        return 0;
    }
    if (argc >= 3 && std::strcmp(argv[1], "planes") == 0) {
        cmd_planes(std::strtoull(argv[2], nullptr, 10));
        return 0;
    }
    std::fprintf(stderr, "usage: %s census N | planes QMAX\n", argv[0]);
    return 2;
}
