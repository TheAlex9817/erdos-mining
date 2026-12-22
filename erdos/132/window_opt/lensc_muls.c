/* lensc.c -- exact fixed-point interval branch and bound for the Erdos #132
 * lens reduction: a faithful C port of ../structural_even/lens.py (same
 * outward rounding, same prunes, same split order, same stack order).
 *
 * Fixed point denominator D = 2^60, signed __int128 endpoints.
 *
 * Modes:
 *   ./lensc dedup  <nc> <cases.txt> <out.txt>
 *   ./lensc search <cases.txt> <nc> <t0> .. <t(nc-1)> <cap> <eps_bits>
 *                  <forbid_unit 0|1> <extra_count|-1> <threads> <maxcases|0>
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <omp.h>
#include <math.h>

typedef __int128 i128;
typedef unsigned __int128 u128;

#define KBITS 60
#define MAXNC 6
#define MAXITEMS 12
#define MAXV (MAXITEMS + 2)
#define MAXPAIRS ((MAXV * (MAXV - 1)) / 2)
#define MAXPOS (2 * MAXNC * MAXNC)
#define MAXGROUP 480

/* HP=0 compiles the engine without the Hopf-Pannwitz prune (for the
 * baseline comparison in logs/full_k5.log). */
#ifndef HP
#define HP 1
#endif

static const i128 D = ((i128)1) << KBITS;

typedef struct { i128 lo, hi; } Iv;

static inline Iv iv(i128 lo, i128 hi) { Iv r; r.lo = lo; r.hi = hi; return r; }
static inline i128 ifloordiv(i128 a, i128 b) {          /* b > 0, floor */
    i128 q = a / b;
    if (a % b != 0 && a < 0) q--;
    return q;
}
static inline i128 iceildiv(i128 a, i128 b) {          /* b > 0, ceil */
    i128 q = a / b;
    if (a % b != 0 && a > 0) q++;
    return q;
}
static inline Iv iadd(Iv a, Iv b) { return iv(a.lo + b.lo, a.hi + b.hi); }
static inline Iv isub(Iv a, Iv b) { return iv(a.lo - b.hi, a.hi - b.lo); }

static inline Iv imul(Iv a, Iv b) {
    i128 p0 = a.lo * b.lo, p1 = a.lo * b.hi, p2 = a.hi * b.lo, p3 = a.hi * b.hi;
    i128 mn = p0, mx = p0;
    if (p1 < mn) mn = p1; if (p1 > mx) mx = p1;
    if (p2 < mn) mn = p2; if (p2 > mx) mx = p2;
    if (p3 < mn) mn = p3; if (p3 > mx) mx = p3;
    return iv(ifloordiv(mn, D), iceildiv(mx, D));
}
/* All coordinates, differences and squared distances in this engine are
   bounded by D = 2^60 in absolute value, so both factors fit in int64 and
   a single 64x64->128 multiply is exact (and much cheaper than the generic
   128x128 product). */
static inline i128 muls(i128 a, i128 b) {
    return (i128)(int64_t)a * (i128)(int64_t)b;
}
static inline Iv isq(Iv a) {
    if (a.lo >= 0) return iv(ifloordiv(muls(a.lo, a.lo), D), iceildiv(muls(a.hi, a.hi), D));
    if (a.hi <= 0) return iv(ifloordiv(muls(a.hi, a.hi), D), iceildiv(muls(a.lo, a.lo), D));
    i128 m1 = muls(a.lo, a.lo), m2 = muls(a.hi, a.hi);
    i128 m = m1 > m2 ? m1 : m2;
    return iv(0, iceildiv(m, D));
}
static inline Iv ihalf(Iv a) { return iv(ifloordiv(a.lo, 2), iceildiv(a.hi, 2)); }

static int bitlen128(u128 v) {
    uint64_t hi = (uint64_t)(v >> 64), lo = (uint64_t)v;
    if (hi) return 128 - __builtin_clzll(hi);
    if (lo) return 64 - __builtin_clzll(lo);
    return 0;
}
static u128 isqrt128(u128 v) {
    if (v == 0) return 0;
    /* The x87 sqrt has a 64-bit mantissa, so for v < 2^122 this estimate is
       within a couple of units of floor(sqrt(v)).  The two correction loops
       make the result exact for ANY starting estimate. */
    long double vd = (long double)(uint64_t)(v >> 64) * 18446744073709551616.0L
                   + (long double)(uint64_t)v;
    u128 x = (u128)(uint64_t)sqrtl(vd);
    while (x > 0 && x * x > v) x--;
    while ((x + 1) * (x + 1) <= v) x++;
    return x;
}
static inline i128 isqrt_lo(Iv a) {
    i128 x = a.lo > 0 ? a.lo : 0;
    return (i128)isqrt128((u128)x * (u128)D);
}
static inline i128 isqrt_hi(Iv a) {
    i128 x = a.hi > 0 ? a.hi : 0;
    u128 v = (u128)x * (u128)D;
    u128 h = isqrt128(v);
    if (h * h < v) h++;
    return (i128)h;
}
static inline Iv isq_rt(Iv a) { return iv(isqrt_lo(a), isqrt_hi(a)); }

static inline Iv dist2iv(Iv x1, Iv y1, Iv x2, Iv y2) {
    Iv dx = isub(x1, x2), dy = isub(y1, y2);
    return iadd(isq(dx), isq(dy));
}

static int g_dump = 0;

typedef struct { int i, j, s; } Item;
typedef struct { Iv b[MAXNC]; } Box;

typedef struct {
    int nc, n;
    Item items[MAXITEMS];
    int target[MAXNC];
    int extra_count;
    int forbid_unit;
    int cap, eps_bits;
} Ctx;

typedef struct {
    int poss[MAXPAIRS][MAXNC + 1];
    int nposs[MAXPAIRS];
    int six[MAXPAIRS];
    int nsix;
    int assign[MAXPAIRS];
    u128 matchR[MAXNC + 1];
    int cap_left[MAXNC + 1];
    int ncls;
} Match;

static inline int lowbit128(u128 x) {
    uint64_t lo = (uint64_t)x;
    return lo ? __builtin_ctzll(lo) : 64 + __builtin_ctzll((uint64_t)(x >> 64));
}
static int aug(Match *M, int sp, int *seen) {
    int p = M->six[sp];
    for (int a = 0; a < M->nposs[p]; a++) {
        int q = M->poss[p][a];
        if (seen[q]) continue;
        seen[q] = 1;
        if (M->cap_left[q] > 0) {
            M->cap_left[q]--;
            M->assign[sp] = q;
            M->matchR[q] |= ((u128)1 << sp);
            return 1;
        }
        u128 mm = M->matchR[q];
        while (mm) {
            int r = lowbit128(mm);
            mm &= mm - 1;
            if (aug(M, r, seen)) {
                M->matchR[q] &= ~((u128)1 << r);
                M->assign[sp] = q;
                M->matchR[q] |= ((u128)1 << sp);
                return 1;
            }
        }
    }
    return 0;
}
static int matching(Match *M) {
    for (int q = 0; q <= M->ncls; q++) M->matchR[q] = 0;
    for (int sp = 0; sp < M->nsix; sp++) {
        int seen[MAXNC + 1] = {0};
        M->assign[sp] = -1;
        if (!aug(M, sp, seen)) return 0;
    }
    return 1;
}

static inline int tri_fail(Iv s1, Iv s2, Iv s3) {
    return isqrt_lo(s1) > isqrt_hi(s2) + isqrt_hi(s3);
}


/* ---------- two-distance clique prune (see ../window_close/twodist.py) ----------
   LEMMA (proved exactly by twodist.py): a planar set of >= 6 distinct points
   has at least 3 distinct pairwise distances.  Hence if >= 6 of our 10 points
   have every pairwise squared distance forced into one fixed pair {t1,t2} of
   classes, the box is infeasible.  Sound for every box: in a valid
   configuration every pair's true squared distance is a class value, so it
   lies in its poss set, and the 6 points are distinct. */
static int clique_rec(unsigned *adj, unsigned cand, int need) {
    if (need <= 0) return 1;
    while (cand) {
        int v = __builtin_ctz(cand);
        cand &= cand - 1u;
        if (__builtin_popcount(cand & adj[v]) < need - 1) continue;
        if (clique_rec(adj, cand & adj[v], need - 1)) return 1;
    }
    return 0;
}
static int two_class_clique(const unsigned *pm, int V, int ncls) {
    for (int t1 = 0; t1 < ncls; t1++)
        for (int t2 = t1; t2 < ncls; t2++) {
            unsigned allowed = (1u << t1) | (1u << t2);
            unsigned adj[MAXV];
            for (int z = 0; z < V; z++) adj[z] = 0u;
            int p = 0;
            for (int a = 0; a < V; a++)
                for (int b = a + 1; b < V; b++) {
                    if (a == 0 && b == 1) continue;
                    if ((pm[p] & ~allowed) == 0) { adj[a] |= 1u << b; adj[b] |= 1u << a; }
                    p++;
                }
            unsigned all = (V >= 32) ? ~0u : ((1u << V) - 1u);
            if (clique_rec(adj, all, 6)) return 1;
        }
    return 0;
}


/* ---------- exact interval narrowing (branch-and-prune propagation) ----------
   For a pair (t,s) whose squared-distance interval d2 meets exactly ONE class
   interval U[q], every solution in the box has d2 = u_q, hence u_q in d2:
   intersecting U[q] with d2 preserves all solutions.  Iterated to a fixpoint.
   The narrowed box is written back (it is a superset of every solution). */
static void compute_points(Ctx *cx, const Iv *U, Iv *px, Iv *py, int *ok) {
    *ok = 1;
    px[0] = iv(0, 0); py[0] = iv(0, 0);
    px[1] = iv(D, D); py[1] = iv(0, 0);
    for (int t = 0; t < cx->n; t++) {
        int i = cx->items[t].i, j = cx->items[t].j, s = cx->items[t].s;
        Iv x = ihalf(iadd(isub(U[i], U[j]), iv(D, D)));
        Iv h2 = isub(U[i], isq(x));
        if (h2.hi < 0) { *ok = 0; return; }
        if (h2.lo < 0) h2.lo = 0;
        Iv h = isq_rt(h2);
        px[2 + t] = x;
        py[2 + t] = (s > 0) ? h : iv(-h.hi, -h.lo);
    }
}
static int narrow_pass(Ctx *cx, Iv *box, Iv *pxo, Iv *pyo, Iv *d2o, unsigned *pmo) {
    int nc = cx->nc;
    int V = 2 + cx->n;
    int nextra = (cx->extra_count >= 0) ? 1 : 0;
    for (int round = 0; round < 64; round++) {
        Iv Uall[MAXNC + 1];
        for (int t = 0; t < nc; t++) Uall[t] = box[t];
        if (nextra) Uall[nc] = iv(D, D);
        int ncls = nc + nextra;
        Iv px[MAXV], py[MAXV];
        int ok;
        compute_points(cx, box, px, py, &ok);
        if (!ok) return 0;
        int changed = 0;
        int p = 0;
        for (int t = 0; t < V; t++)
            for (int s = t + 1; s < V; s++) {
                if (t == 0 && s == 1) continue;
                Iv d2 = dist2iv(px[t], py[t], px[s], py[s]);
                if (s >= 2) {
                    if (d2.hi <= 0) return 0;
                    if (cx->forbid_unit && d2.lo >= D) return 0;
                }
                unsigned mask = 0;
                for (int q = 0; q < ncls; q++)
                    if (d2.lo <= Uall[q].hi && Uall[q].lo <= d2.hi) mask |= 1u << q;
                if (mask == 0) return 0;
                if ((mask & (mask - 1)) == 0) {
                    int last = __builtin_ctz(mask);
                    if (last < nc) {
                        Iv nU = iv(Uall[last].lo > d2.lo ? Uall[last].lo : d2.lo,
                                  Uall[last].hi < d2.hi ? Uall[last].hi : d2.hi);
                        if (Uall[last].lo != nU.lo || Uall[last].hi != nU.hi) {
                            box[last] = nU;
                            Uall[last] = nU;
                            changed = 1;
                        }
                    }
                }
                d2o[p] = d2;
                pmo[p] = mask;
                p++;
            }
        for (int t = 0; t < V; t++) { pxo[t] = px[t]; pyo[t] = py[t]; }
        if (!changed) return 1;
    }
    return 2;
}

/* ---------- two circles meet at most twice (generalised) ----------
   For distinct points a,b and classes t1,t2, every point c with
   poss(a,c) <= {t1} and poss(b,c) <= {t2} satisfies |ca|^2 = u_t1,
   |cb|^2 = u_t2, i.e. lies on the intersection of two fixed circles: at
   most 2 distinct points.  Three such c's are a contradiction. */
static int two_circles(const Match *M, int V, int ncls, const int pidx[MAXV][MAXV]) {
    for (int a = 0; a < V; a++)
        for (int b = a + 1; b < V; b++) {
            int cnt[MAXNC + 1][MAXNC + 1];
            for (int x = 0; x <= ncls; x++)
                for (int y = 0; y <= ncls; y++) cnt[x][y] = 0;
            for (int c = 0; c < V; c++) {
                if (c == a || c == b) continue;
                int p1 = pidx[a][c], p2 = pidx[b][c];
                if (M->nposs[p1] != 1 || M->nposs[p2] != 1) continue;
                int t1 = M->poss[p1][0], t2 = M->poss[p2][0];
                if (++cnt[t1][t2] > 2) return 1;
            }
        }
    return 0;
}


/* ---------- pentagon rigidity ----------
   The only planar 5-point set with at most 2 distinct distances is the
   regular pentagon (Theorem C of ../structural, checked exactly in
   ../structural/scripts/two_distance.py): 5 sides at s and 5 diagonals at
   phi^2 s, phi^2 = (3+sqrt5)/2.  Hence if 5 lens points have every mutual
   distance forced into one {t1,t2}, either the class counts are < 5 or the
   two class values are not in ratio phi^2: impossible. */
static int ratio_ok(Iv small, Iv big) {
    /* 2.618 < phi^2 < 2.619 (exact rational brackets: (2*2618/1000-3)^2 < 5
       and (2*2619/1000-3)^2 > 5).  Need big cap [2.618 slo, 2.619 shi] != 0. */
    i128 lo = ifloordiv(small.lo * 2618, 1000);
    i128 hi = iceildiv(small.hi * 2619, 1000);
    return big.lo <= hi && lo <= big.hi;
}
#ifdef PENT
static long g_pent_found, g_pent_kill;
static int pentagon(const Match *M, const unsigned *pm, int V, int ncls,
                    const int pidx[MAXV][MAXV], const int *cnt, const Iv *U) {
    for (int t1 = 0; t1 < ncls; t1++)
    for (int t2 = t1 + 1; t2 < ncls; t2++) {
        unsigned allowed = (1u << t1) | (1u << t2);
        unsigned adj[MAXV];
        for (int z = 0; z < V; z++) adj[z] = 0u;
        for (int a = 2; a < V; a++)
        for (int b = a + 1; b < V; b++) {
            int p = pidx[a][b];
            if ((pm[p] & ~allowed) == 0) { adj[a] |= 1u << b; adj[b] |= 1u << a; }
        }
        unsigned cand = 0u;
        for (int a = 2; a < V; a++) cand |= 1u << a;
        if (!clique_rec(adj, cand, 5)) continue;
        g_pent_found++;
        if (cnt[t1] < 5 || cnt[t2] < 5) { g_pent_kill++; return 1; }
        if (!ratio_ok(U[t1], U[t2]) && !ratio_ok(U[t2], U[t1])) { g_pent_kill++; return 1; }
    }
    return 0;
}
#endif

#ifdef CLQ3
/* g(3) = 7 [LITERATURE: Erdos-Fishburn; used by ../n8 and ../n9]: 8 points
   with every mutual distance in a fixed triple of classes is impossible. */
static int three_class_clique(const unsigned *pm, int V, int ncls) {
    for (int t1 = 0; t1 < ncls; t1++)
    for (int t2 = t1 + 1; t2 < ncls; t2++)
    for (int t3 = t2 + 1; t3 < ncls; t3++) {
        unsigned allowed = (1u << t1) | (1u << t2) | (1u << t3);
        unsigned adj[MAXV];
        for (int z = 0; z < V; z++) adj[z] = 0u;
        int p = 0;
        for (int a = 0; a < V; a++)
        for (int b = a + 1; b < V; b++) {
            if (a == 0 && b == 1) continue;
            if ((pm[p] & ~allowed) == 0) { adj[a] |= 1u << b; adj[b] |= 1u << a; }
            p++;
        }
        unsigned all = (V >= 32) ? ~0u : ((1u << V) - 1u);
        if (clique_rec(adj, all, 8)) return 1;
    }
    return 0;
}
#endif

/* returns 1 iff the box may contain a solution (all prunes are necessary) */
/* returns 1 iff the box may contain a solution (all prunes are necessary) */
static int prune(Ctx *cx, Iv *box) {
    int nc = cx->nc, n = cx->n;
    int V = 2 + n;
    Iv px[MAXV], py[MAXV];
    Iv d2v[MAXPAIRS];
    unsigned pm[MAXPAIRS];
    int reuse = 0;
#ifdef NARROW
    {
        int nr = narrow_pass(cx, box, px, py, d2v, pm);
        if (!nr) return 0;
        reuse = (nr == 1);
    }
#endif
    Iv U[MAXNC];
    for (int t = 0; t < nc; t++) U[t] = box[t];
    Iv Uall[MAXNC + 1];
    int ncls = nc;
    for (int t = 0; t < nc; t++) Uall[t] = U[t];
    if (cx->extra_count >= 0) Uall[ncls++] = iv(D, D);

    if (!reuse) {
        px[0] = iv(0, 0); py[0] = iv(0, 0);
        px[1] = iv(D, D); py[1] = iv(0, 0);
        for (int t = 0; t < n; t++) {
            int i = cx->items[t].i, j = cx->items[t].j, s = cx->items[t].s;
            Iv x = ihalf(iadd(isub(U[i], U[j]), iv(D, D)));
            Iv h2 = isub(U[i], isq(x));
            if (h2.hi < 0) return 0;
            if (h2.lo < 0) h2.lo = 0;
            Iv h = isq_rt(h2);
            px[2 + t] = x;
            py[2 + t] = (s > 0) ? h : iv(-h.hi, -h.lo);
        }
    }
#ifdef CHECK_REUSE
    else {
        Iv qx[MAXV], qy[MAXV];
        qx[0] = iv(0, 0); qy[0] = iv(0, 0);
        qx[1] = iv(D, D); qy[1] = iv(0, 0);
        for (int t = 0; t < n; t++) {
            int i = cx->items[t].i, j = cx->items[t].j, s = cx->items[t].s;
            Iv x = ihalf(iadd(isub(U[i], U[j]), iv(D, D)));
            Iv h2 = isub(U[i], isq(x));
            if (h2.hi < 0) { fprintf(stderr, "REUSE POS H2\n"); exit(3); }
            if (h2.lo < 0) h2.lo = 0;
            Iv h = isq_rt(h2);
            qx[2 + t] = x;
            qy[2 + t] = (s > 0) ? h : iv(-h.hi, -h.lo);
        }
        for (int t = 0; t < V; t++)
            if (qx[t].lo != px[t].lo || qx[t].hi != px[t].hi ||
                qy[t].lo != py[t].lo || qy[t].hi != py[t].hi) {
                fprintf(stderr, "REUSE POS MISMATCH t=%d\n", t); exit(3);
            }
    }
#endif

    int nA[MAXNC] = {0}, nB[MAXNC] = {0};
    for (int t = 0; t < n; t++) { nA[cx->items[t].i]++; nB[cx->items[t].j]++; }
    int cnt[MAXNC + 1];
    for (int t = 0; t < nc; t++) {
        cnt[t] = cx->target[t] - nA[t] - nB[t];
        if (cnt[t] < 0) return 0;
    }
    if (cx->extra_count >= 0) cnt[ncls - 1] = cx->extra_count;
    int csum = 0;
    for (int t = 0; t < ncls; t++) csum += cnt[t];
    if (csum != n * (n - 1) / 2) return 0;
    for (int t = 0; t < nc; t++) {
        if (U[t].hi <= 0 || U[t].lo >= D) return 0;
        if (cx->forbid_unit && U[t].lo >= D) return 0;
    }

    /* Hopf-Pannwitz consequences for the largest class t* (valid in the unique
       diameter setting): a_t* >= 2, b_t* >= 2, c_t* <= L, a_t* + b_t* >= 3,
       where L = n = number of lens points.  A class t can be the largest only
       if U[t].hi >= U[s].lo for every s. */
    if (cx->forbid_unit && HP) {
        int any_ok = 0;
        for (int t = 0; t < nc && !any_ok; t++) {
            int could = 1;
            for (int s = 0; s < nc; s++)
                if (s != t && U[t].hi < U[s].lo) { could = 0; break; }
            if (!could) continue;
            if (nA[t] >= 2 && nB[t] >= 2 && cnt[t] <= n && nA[t] + nB[t] >= 3) any_ok = 1;
        }
        if (!any_ok) return 0;
    }

    static _Thread_local Match M;
    static _Thread_local i128 sqlo[MAXPAIRS + 1], sqhi[MAXPAIRS + 1];
    static _Thread_local int pidx[MAXV][MAXV];
    M.ncls = ncls; M.nsix = 0;
    pidx[0][1] = pidx[1][0] = MAXPAIRS;   /* AB: distance exactly 1 */
    sqlo[MAXPAIRS] = sqhi[MAXPAIRS] = isqrt_lo(iv(D, D));
    int np = 0;
    for (int t = 0; t < V; t++) {
        for (int s2 = t + 1; s2 < V; s2++) {
            if (t == 0 && s2 == 1) continue;
            Iv d2;
            unsigned msk;
            if (reuse) { d2 = d2v[np]; msk = pm[np]; }
            else {
                d2 = dist2iv(px[t], py[t], px[s2], py[s2]);
                msk = 0;
                for (int q = 0; q < ncls; q++)
                    if (d2.lo <= Uall[q].hi && Uall[q].lo <= d2.hi) msk |= 1u << q;
            }
#ifdef CHECK_REUSE
            if (reuse) {
                Iv d2b = dist2iv(px[t], py[t], px[s2], py[s2]);
                unsigned mb = 0;
                for (int q = 0; q < ncls; q++)
                    if (d2b.lo <= Uall[q].hi && Uall[q].lo <= d2b.hi) mb |= 1u << q;
                if (d2b.lo != d2.lo || d2b.hi != d2.hi || mb != msk) {
                    fprintf(stderr, "REUSE D2 MISMATCH np=%d\n", np); exit(3);
                }
            }
#endif
            if (s2 >= 2) {
                if (d2.hi <= 0) return 0;
                if (cx->forbid_unit && d2.lo >= D) return 0;
            }
            if (msk == 0) return 0;
            int m = 0;
            for (unsigned z = msk; z; z &= z - 1) M.poss[np][m++] = __builtin_ctz(z);
            M.nposs[np] = m;
            pm[np] = msk;
            pidx[t][s2] = pidx[s2][t] = np;
            sqlo[np] = isqrt_lo(d2);
            sqhi[np] = isqrt_hi(d2);
            if (t >= 2) M.six[M.nsix++] = np;
            np++;
        }
    }
    for (int t = 0; t < ncls; t++) M.cap_left[t] = cnt[t];
    if (!matching(&M)) return 0;

    if (two_class_clique(pm, V, ncls)) return 0;
#ifdef PENT
    if (pentagon(&M, pm, V, ncls, pidx, cnt, U)) return 0;
#endif
#ifdef CLQ3
    if (three_class_clique(pm, V, ncls)) return 0;
#endif
#ifdef CIRC2
    if (two_circles(&M, V, ncls, pidx)) return 0;
#endif

    for (int q = 0; q < ncls; q++) {
        static _Thread_local int adj[MAXV][MAXV];
        memset(adj, 0, sizeof adj);
        int p = 0;
        for (int t = 0; t < V; t++)
            for (int s2 = t + 1; s2 < V; s2++) {
                if (t == 0 && s2 == 1) continue;
                if (pm[p] == (1u << q)) adj[t][s2] = adj[s2][t] = 1;
                p++;
            }
        for (int a = 0; a < V; a++)
            for (int b = a + 1; b < V; b++) {
                if (!adj[a][b]) continue;
                int common[MAXV], ncom = 0;
                for (int c = 0; c < V; c++) if (adj[a][c] && adj[b][c]) common[ncom++] = c;
                if (ncom > 2) return 0;
                int cl[MAXV], ncl = 0;
                for (int c = 0; c < ncom; c++) if (common[c] > b) cl[ncl++] = common[c];
                for (int ii = 0; ii < ncl; ii++)
                    for (int jj = ii + 1; jj < ncl; jj++)
                        if (adj[cl[ii]][cl[jj]]) return 0;
            }
    }

    for (int a = 0; a < V; a++)
        for (int b = a + 1; b < V; b++)
            for (int c = b + 1; c < V; c++) {
                int iab = pidx[a][b], iac = pidx[a][c], ibc = pidx[b][c];
                if (sqlo[iab] > sqhi[iac] + sqhi[ibc] ||
                    sqlo[iac] > sqhi[iab] + sqhi[ibc] ||
                    sqlo[ibc] > sqhi[iab] + sqhi[iac]) return 0;
            }
    return 1;
}

static int bb_case(Ctx *cx, int *survivors, int *capped) {
    int dim = cx->nc, cap = cx->cap;
    Box *stack = malloc((size_t)(cap + 16) * sizeof(Box));
    if (!stack) { fprintf(stderr, "oom\n"); exit(1); }
    int sp = 0;
    Box root;
    for (int t = 0; t < dim; t++) root.b[t] = iv(0, D);
    stack[sp++] = root;
    int nodes = 0;
    *survivors = 0;
    *capped = 0;
    i128 eps = D >> cx->eps_bits;
    while (sp) {
        Box box = stack[--sp];
        nodes++;
        if (nodes > cap) { *capped = 1; free(stack); return nodes; }
        if (!prune(cx, box.b)) continue;
        i128 maxw = -1; int arg = 0;
        for (int t = 0; t < dim; t++) {
            i128 w = box.b[t].hi - box.b[t].lo;
            if (w > maxw) { maxw = w; arg = t; }
        }
        if (maxw <= eps) {
            (*survivors)++;
            if (g_dump) {
                printf("BOX");
                for (int t = 0; t < dim; t++)
                    printf(" [%.12g,%.12g]", (double)box.b[t].lo / (double)D,
                           (double)box.b[t].hi / (double)D);
                printf("\n");
            }
            continue;
        }
        i128 lo = box.b[arg].lo, hi = box.b[arg].hi, mid = (lo + hi) / 2;
        if (mid <= lo || mid >= hi) {
            (*survivors)++;
            if (g_dump) printf("BOX-DEGENERATE\n");
            continue;
        }
        Box b1 = box, b2 = box;
        b1.b[arg].hi = mid;
        b2.b[arg].lo = mid;
        stack[sp++] = b2;
        stack[sp++] = b1;
    }
    free(stack);
    return nodes;
}

static int *load_ints(const char *path, long *count) {
    FILE *f = fopen(path, "r");
    if (!f) { perror(path); exit(1); }
    long cap = 1 << 16, n = 0;
    int *a = malloc((size_t)cap * sizeof(int));
    int x;
    while (fscanf(f, "%d", &x) == 1) {
        if (n == cap) { cap *= 2; a = realloc(a, (size_t)cap * sizeof(int)); }
        a[n++] = x;
    }
    fclose(f);
    *count = n;
    return a;
}

static int gmaps[MAXGROUP][MAXPOS];
static int ngmaps;
static int g_nc;

static void build_group(int nc) {
    g_nc = nc;
    ngmaps = 0;
    int npos = 2 * nc * nc;
    int perm[MAXNC];
    for (int t = 0; t < nc; t++) perm[t] = t;
    while (1) {
        for (int swap = 0; swap < 2; swap++)
            for (int mir = 0; mir < 2; mir++) {
                for (int idx = 0; idx < npos; idx++) {
                    int q = idx / 2, sb = idx % 2;
                    int i = q / nc, j = q % nc;
                    int a = perm[i], b = perm[j];
                    if (swap) { int tmp = a; a = b; b = tmp; }
                    if (mir) sb = 1 - sb;
                    gmaps[ngmaps][idx] = (a * nc + b) * 2 + sb;
                }
                ngmaps++;
            }
        int t = nc - 2;
        while (t >= 0 && perm[t] > perm[t + 1]) t--;
        if (t < 0) break;
        int u = nc - 1;
        while (perm[u] < perm[t]) u--;
        int tmp = perm[t]; perm[t] = perm[u]; perm[u] = tmp;
        for (int a = t + 1, b = nc - 1; a < b; a++, b--) { tmp = perm[a]; perm[a] = perm[b]; perm[b] = tmp; }
    }
}

static uint64_t canon(const unsigned char *it, int nitems) {
    unsigned char tmp[MAXITEMS];
    uint64_t best = ~(uint64_t)0;
    for (int g = 0; g < ngmaps; g++) {
        for (int t = 0; t < nitems; t++) tmp[t] = (unsigned char)gmaps[g][it[t]];
        for (int a = 1; a < nitems; a++) {
            unsigned char v = tmp[a]; int b = a - 1;
            while (b >= 0 && tmp[b] > v) { tmp[b + 1] = tmp[b]; b--; }
            tmp[b + 1] = v;
        }
        uint64_t code = 0;
        for (int t = 0; t < nitems; t++) code |= ((uint64_t)tmp[t]) << (6 * t);
        if (code < best) best = code;
    }
    return best;
}

static int cmp_u64(const void *a, const void *b) {
    uint64_t x = *(const uint64_t *)a, y = *(const uint64_t *)b;
    return x < y ? -1 : x > y ? 1 : 0;
}

static int mode_dedup(int nc, const char *in, const char *out) {
    build_group(nc);
    int nitems = 2 * nc;
    long nints;
    int *a = load_ints(in, &nints);
    if (nints % (3 * nitems) != 0) { fprintf(stderr, "bad cases file\n"); return 1; }
    long ncases = nints / (3 * nitems);
    uint64_t *keys = malloc((size_t)ncases * sizeof(uint64_t));
    unsigned char it[MAXITEMS];
    for (long c = 0; c < ncases; c++) {
        for (int t = 0; t < nitems; t++) {
            int i = a[(c * nitems + t) * 3], j = a[(c * nitems + t) * 3 + 1], s = a[(c * nitems + t) * 3 + 2];
            it[t] = (unsigned char)(((i * nc + j) * 2) + (s > 0));
        }
        keys[c] = canon(it, nitems);
    }
    qsort(keys, (size_t)ncases, sizeof(uint64_t), cmp_u64);
    long nun = 0;
    for (long c = 0; c < ncases; c++)
        if (c == 0 || keys[c] != keys[c - 1]) keys[nun++] = keys[c];
    FILE *fo = fopen(out, "w");
    if (!fo) { perror(out); return 1; }
    for (long c = 0; c < nun; c++) {
        uint64_t code = keys[c];
        for (int t = 0; t < nitems; t++) {
            int idx = (int)((code >> (6 * t)) & 63);
            int q = idx / 2, sb = idx % 2;
            fprintf(fo, "%d %d %d ", q / nc, q % nc, sb ? 1 : -1);
        }
        fprintf(fo, "\n");
    }
    fclose(fo);
    printf("cases=%ld unique_orbits=%ld group=%d\n", ncases, nun, ngmaps);
    free(keys); free(a);
    return 0;
}

static int mode_search(const char *in, int nc, int *target, int cap, int eps_bits,
                       int forbid_unit, int extra_count, int threads, long maxcases) {
    int nitems = 2 * nc;
    long nints;
    int *a = load_ints(in, &nints);
    if (nints % (3 * nitems) != 0) { fprintf(stderr, "bad cases file\n"); return 1; }
    long ncases = nints / (3 * nitems);
    if (maxcases > 0 && ncases > maxcases) ncases = maxcases;
    unsigned char *cases = malloc((size_t)ncases * nitems);
    for (long c = 0; c < ncases; c++)
        for (int t = 0; t < nitems; t++) {
            int i = a[(c * nitems + t) * 3], j = a[(c * nitems + t) * 3 + 1], s = a[(c * nitems + t) * 3 + 2];
            cases[c * nitems + t] = (unsigned char)(((i * nc + j) * 2) + (s > 0));
        }
    long tot_nodes = 0, caps = 0, surv_cases = 0;
    double t0 = omp_get_wtime();
    #pragma omp parallel for schedule(dynamic, 1) num_threads(threads) \
        reduction(+:tot_nodes, caps, surv_cases)
    for (long c = 0; c < ncases; c++) {
        Ctx cx;
        cx.nc = nc; cx.n = nitems;
        for (int t = 0; t < nitems; t++) {
            int idx = cases[c * nitems + t];
            int q = idx / 2, sb = idx % 2;
            cx.items[t].i = q / nc; cx.items[t].j = q % nc; cx.items[t].s = sb ? 1 : -1;
        }
        for (int t = 0; t < nc; t++) cx.target[t] = target[t];
        cx.extra_count = extra_count;
        cx.forbid_unit = forbid_unit;
        cx.cap = cap; cx.eps_bits = eps_bits;
        int surv, capped;
        int nodes = bb_case(&cx, &surv, &capped);
        tot_nodes += nodes;
        if (capped) { caps++; _Pragma("omp critical") printf("CAP case=%ld nodes=%d\n", c, nodes); }
        if (surv > 0) {
            surv_cases++;
            #pragma omp critical
            printf("SURVIVOR case=%ld survivors=%d nodes=%d\n", c, surv, nodes);
        }
    }
    double el = omp_get_wtime() - t0;
#ifdef PENT
    fprintf(stderr, "PENT found=%ld kill=%ld\n", g_pent_found, g_pent_kill);
#endif
    printf("SUMMARY cases=%ld nodes=%ld capped=%ld survivor_cases=%ld threads=%d "
           "cap=%d eps_bits=%d elapsed=%.1fs\n",
           ncases, tot_nodes, caps, surv_cases, threads, cap, eps_bits, el);
    free(cases); free(a);
    return (caps == 0 && surv_cases == 0) ? 0 : 2;
}

static void usage(void) {
    fprintf(stderr,
        "usage:\n"
        "  lensc dedup  <nc> <cases.txt> <out.txt>\n"
        "  lensc search <cases.txt> <nc> t0 .. t(nc-1) <cap> <eps_bits>"
        " <forbid 0|1> <extra|-1> <threads> <maxcases|0>\n");
}

int main(int argc, char **argv) {
    if (argc < 2) { usage(); return 1; }
    if (!strcmp(argv[1], "dedup")) {
        if (argc != 5) { usage(); return 1; }
        return mode_dedup(atoi(argv[2]), argv[3], argv[4]);
    }
    if (!strcmp(argv[1], "search")) {
        int pos = 2;
        const char *in = argv[pos++];
        int nc = atoi(argv[pos++]);
        int target[MAXNC];
        for (int t = 0; t < nc; t++) target[t] = atoi(argv[pos++]);
        int cap = atoi(argv[pos++]);
        int eps = atoi(argv[pos++]);
        int forbid = atoi(argv[pos++]);
        int extra = atoi(argv[pos++]);
        int threads = atoi(argv[pos++]);
        long maxcases = atol(argv[pos++]);
        if (pos < argc) g_dump = atoi(argv[pos++]);
        return mode_search(in, nc, target, cap, eps, forbid, extra, threads, maxcases);
    }
    usage();
    return 1;
}
