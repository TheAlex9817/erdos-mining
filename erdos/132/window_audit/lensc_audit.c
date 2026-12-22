/* lensc_audit.c -- audit-instrumented copy of ../window_close/lensc3.c
 * (which is ../window/lensc.c plus the two_class_clique prune).
 *
 * The search itself (exact fixed-point interval arithmetic, all prunes,
 * split order, stack order) is UNCHANGED.  The differences are:
 *   - prune() returns a reason code instead of 0/1 (0 = not pruned), so
 *     every box that is closed says WHICH argument closed it;
 *   - every visited box is written to an optional certificate stream with
 *     its exact bounds and either SPLIT or the closing reason;
 *   - per-case reason counts can be written to an optional summary stream.
 *
 * Certificate format (text, one record per line), documented in README.md:
 *   #CERT v1 nc=.. n=.. target=.. cap=.. eps=.. forbid=.. extra=..
 *   CASE <ci> <i0> <j0> <s0> ... <i7> <j7> <s7>
 *   N <lo0> <hi0> ... <lo3> <hi3> <REASON>   (16 hex digits, D = 2^60)
 *   END <ci> nodes=<n> surv=<s> capped=<c>
 *
 * Fixed point denominator D = 2^60, signed __int128 endpoints.
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <omp.h>

typedef __int128 i128;
typedef unsigned __int128 u128;

#define KBITS 60
#define MAXNC 6
#define MAXITEMS 12
#define MAXV (MAXITEMS + 2)
#define MAXPAIRS ((MAXV * (MAXV - 1)) / 2)
#define MAXPOS (2 * MAXNC * MAXNC)
#define MAXGROUP 480

/* HP=0 compiles the engine without the Hopf-Pannwitz prune. */
#ifndef HP
#define HP 1
#endif

static const i128 D = ((i128)1) << KBITS;

typedef struct { i128 lo, hi; } Iv;

static inline Iv iv(i128 lo, i128 hi) { Iv r; r.lo = lo; r.hi = hi; return r; }
static inline i128 fdiv(i128 a, i128 b) {          /* b > 0, floor */
    i128 q = a / b;
    if (a % b != 0 && a < 0) q--;
    return q;
}
static inline i128 cdiv(i128 a, i128 b) {          /* b > 0, ceil */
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
    return iv(fdiv(mn, D), cdiv(mx, D));
}
static inline Iv isq(Iv a) {
    if (a.lo >= 0) return iv(fdiv(a.lo * a.lo, D), cdiv(a.hi * a.hi, D));
    if (a.hi <= 0) return iv(fdiv(a.hi * a.hi, D), cdiv(a.lo * a.lo, D));
    i128 m1 = a.lo * a.lo, m2 = a.hi * a.hi;
    i128 m = m1 > m2 ? m1 : m2;
    return iv(0, cdiv(m, D));
}
static inline Iv ihalf(Iv a) { return iv(fdiv(a.lo, 2), cdiv(a.hi, 2)); }

static int bitlen128(u128 v) {
    uint64_t hi = (uint64_t)(v >> 64), lo = (uint64_t)v;
    if (hi) return 128 - __builtin_clzll(hi);
    if (lo) return 64 - __builtin_clzll(lo);
    return 0;
}
static u128 isqrt128(u128 v) {
    if (v == 0) return 0;
    u128 x = ((u128)1) << ((bitlen128(v) + 1) / 2);
    while (1) {
        u128 y = (x + v / x) >> 1;
        if (y >= x) break;
        x = y;
    }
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
    int cap_left[MAXNC + 1];
    int ncls;
} Match;

static int aug(Match *M, int sp, int *seen) {
    int p = M->six[sp];
    for (int a = 0; a < M->nposs[p]; a++) {
        int q = M->poss[p][a];
        if (seen[q]) continue;
        seen[q] = 1;
        if (M->cap_left[q] > 0) { M->cap_left[q]--; M->assign[sp] = q; return 1; }
        for (int r = 0; r < M->nsix; r++)
            if (M->assign[r] == q && aug(M, r, seen)) { M->assign[sp] = q; return 1; }
    }
    return 0;
}
static int matching(Match *M) {
    for (int sp = 0; sp < M->nsix; sp++) {
        int seen[MAXNC + 1] = {0};
        if (!aug(M, sp, seen)) return 0;
    }
    return 1;
}

static inline int tri_fail(Iv s1, Iv s2, Iv s3) {
    return isqrt_lo(s1) > isqrt_hi(s2) + isqrt_hi(s3);
}

/* ---------------- certificate reasons ---------------------------------- */
/* Every leaf of the search tree carries exactly one reason.  The verifier
 * re-derives the box and checks the mathematical argument of that reason
 * (see README.md, section "Reason codes"). */
enum {
    R_OK = 0,      /* box not pruned: may contain a solution */
    R_LENS,        /* h^2 = u_i - x^2 < 0: no real lens point */
    R_COUNT,       /* cnt[t] = target[t] - nA[t] - nB[t] < 0 */
    R_CSUM,        /* sum_t cnt[t] != C(n,2) */
    R_RANGE,       /* class interval outside (0,1) */
    R_UNIT,        /* class interval touches the diameter 1 */
    R_HP,          /* Hopf-Pannwitz consequences fail */
    R_DZERO,       /* two lens points coincide (d^2 <= 0) */
    R_DUNIT,       /* a lens pair reaches the diameter */
    R_POSS,        /* a pair has no compatible class */
    R_MATCH,       /* class-capacity matching fails */
    R_CLIQUE2,     /* two-distance clique: 6 points, 2 classes */
    R_COMMON,      /* >2 common neighbours at one class */
    R_K4,          /* K4 at one class (4 equidistant points) */
    R_TRI,         /* triangle inequality on distance intervals */
    R_SPLIT,       /* internal node: box was split */
    R_SURV,        /* survivor box (width <= eps or degenerate split) */
    R_CAP          /* node cap reached */
};
static const char *RN[] = {
    "OK", "LENS", "COUNT", "CSUM", "RANGE", "UNIT", "HP", "DZERO", "DUNIT",
    "POSS", "MATCH", "CLIQUE2", "COMMON", "K4", "TRI", "SPLIT", "SURV", "CAP"
};
#define NREASONS 18

static void cert_node(FILE *f, const Iv *b, int nc, int reason) {
    fputs("N", f);
    for (int t = 0; t < nc; t++) {
        if (b[t].lo < 0 || b[t].hi > D) { fprintf(stderr, "cert: bad bound\n"); exit(3); }
        fprintf(f, " %016llx %016llx",
                (unsigned long long)((u128)b[t].lo),
                (unsigned long long)((u128)b[t].hi));
    }
    fprintf(f, " %s\n", RN[reason]);
}

/* ---------- two-distance clique prune (see ../window_close/twodist.py) ----------
   LEMMA (proved exactly by twodist.py): a planar set of >= 6 distinct points
   has at least 3 distinct pairwise distances.  Hence if >= 6 of our 10 points
   have every pairwise squared distance forced into one fixed pair {t1,t2} of
   classes, the box is infeasible. */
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
static int two_class_clique(const Match *M, int V, int ncls) {
    for (int t1 = 0; t1 < ncls; t1++)
        for (int t2 = t1; t2 < ncls; t2++) {
            unsigned adj[MAXV];
            for (int z = 0; z < V; z++) adj[z] = 0u;
            int p = 0;
            for (int a = 0; a < V; a++)
                for (int b = a + 1; b < V; b++) {
                    if (a == 0 && b == 1) continue;   /* AB consumes no poss index */
                    int ok = 1;
                    for (int z = 0; z < M->nposs[p]; z++) {
                        int q = M->poss[p][z];
                        if (q != t1 && q != t2) { ok = 0; break; }
                    }
                    if (ok) { adj[a] |= 1u << b; adj[b] |= 1u << a; }
                    p++;
                }
            unsigned all = (V >= 32) ? ~0u : ((1u << V) - 1u);
            if (clique_rec(adj, all, 6)) return 1;
        }
    return 0;
}

/* returns 0 iff the box may contain a solution; otherwise the reason code
 * of the first prune that closed it (same order as lensc3.c). */
static int prune(Ctx *cx, const Iv *box) {
    int nc = cx->nc, n = cx->n;
    Iv U[MAXNC];
    for (int t = 0; t < nc; t++) U[t] = box[t];
    Iv Uall[MAXNC + 1];
    int ncls = nc;
    for (int t = 0; t < nc; t++) Uall[t] = U[t];
    if (cx->extra_count >= 0) Uall[ncls++] = iv(D, D);

    Iv px[MAXV], py[MAXV];
    px[0] = iv(0, 0); py[0] = iv(0, 0);
    px[1] = iv(D, D); py[1] = iv(0, 0);
    for (int t = 0; t < n; t++) {
        int i = cx->items[t].i, j = cx->items[t].j, s = cx->items[t].s;
        Iv x = ihalf(iadd(isub(U[i], U[j]), iv(D, D)));
        Iv h2 = isub(U[i], isq(x));
        if (h2.hi < 0) return R_LENS;
        if (h2.lo < 0) h2.lo = 0;
        Iv h = isq_rt(h2);
        px[2 + t] = x;
        py[2 + t] = (s > 0) ? h : iv(-h.hi, -h.lo);
    }
    int V = 2 + n;
    int nA[MAXNC] = {0}, nB[MAXNC] = {0};
    for (int t = 0; t < n; t++) { nA[cx->items[t].i]++; nB[cx->items[t].j]++; }
    int cnt[MAXNC + 1];
    for (int t = 0; t < nc; t++) {
        cnt[t] = cx->target[t] - nA[t] - nB[t];
        if (cnt[t] < 0) return R_COUNT;
    }
    if (cx->extra_count >= 0) cnt[ncls - 1] = cx->extra_count;
    int csum = 0;
    for (int t = 0; t < ncls; t++) csum += cnt[t];
    if (csum != n * (n - 1) / 2) return R_CSUM;
    for (int t = 0; t < nc; t++) {
        if (U[t].hi <= 0 || U[t].lo >= D) return R_RANGE;
        if (cx->forbid_unit && U[t].lo >= D) return R_UNIT;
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
        if (!any_ok) return R_HP;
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
            Iv d2 = dist2iv(px[t], py[t], px[s2], py[s2]);
            if (s2 >= 2) {
                if (d2.hi <= 0) return R_DZERO;
                if (cx->forbid_unit && d2.lo >= D) return R_DUNIT;
            }
            int m = 0;
            for (int q = 0; q < ncls; q++)
                if (d2.lo <= Uall[q].hi && Uall[q].lo <= d2.hi) M.poss[np][m++] = q;
            if (m == 0) return R_POSS;
            M.nposs[np] = m;
            pidx[t][s2] = pidx[s2][t] = np;
            sqlo[np] = isqrt_lo(d2);
            sqhi[np] = isqrt_hi(d2);
            if (t >= 2) M.six[M.nsix++] = np;
            np++;
        }
    }
    for (int t = 0; t < ncls; t++) M.cap_left[t] = cnt[t];
    for (int sp = 0; sp < M.nsix; sp++) M.assign[sp] = -1;
    if (!matching(&M)) return R_MATCH;

    if (two_class_clique(&M, V, ncls)) return R_CLIQUE2;

    for (int q = 0; q < ncls; q++) {
        static _Thread_local int adj[MAXV][MAXV];
        memset(adj, 0, sizeof adj);
        int p = 0;
        for (int t = 0; t < V; t++)
            for (int s2 = t + 1; s2 < V; s2++) {
                if (t == 0 && s2 == 1) continue;
                if (M.nposs[p] == 1 && M.poss[p][0] == q) adj[t][s2] = adj[s2][t] = 1;
                p++;
            }
        for (int a = 0; a < V; a++)
            for (int b = a + 1; b < V; b++) {
                if (!adj[a][b]) continue;
                int common[MAXV], ncom = 0;
                for (int c = 0; c < V; c++) if (adj[a][c] && adj[b][c]) common[ncom++] = c;
                if (ncom > 2) return R_COMMON;
                int cl[MAXV], ncl = 0;
                for (int c = 0; c < ncom; c++) if (common[c] > b) cl[ncl++] = common[c];
                for (int ii = 0; ii < ncl; ii++)
                    for (int jj = ii + 1; jj < ncl; jj++)
                        if (adj[cl[ii]][cl[jj]]) return R_K4;
            }
    }

    for (int a = 0; a < V; a++)
        for (int b = a + 1; b < V; b++)
            for (int c = b + 1; c < V; c++) {
                int iab = pidx[a][b], iac = pidx[a][c], ibc = pidx[b][c];
                if (sqlo[iab] > sqhi[iac] + sqhi[ibc] ||
                    sqlo[iac] > sqhi[iab] + sqhi[ibc] ||
                    sqlo[ibc] > sqhi[iab] + sqhi[iac]) return R_TRI;
            }
    return R_OK;
}

static int bb_case(Ctx *cx, int *survivors, int *capped, FILE *cert, long *rcount) {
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
        if (nodes > cap) {
            if (cert) cert_node(cert, box.b, dim, R_CAP);
            rcount[R_CAP]++;
            *capped = 1; free(stack); return nodes;
        }
        int r = prune(cx, box.b);
        if (r) {
            if (cert) cert_node(cert, box.b, dim, r);
            rcount[r]++;
            continue;
        }
        i128 maxw = -1; int arg = 0;
        for (int t = 0; t < dim; t++) {
            i128 w = box.b[t].hi - box.b[t].lo;
            if (w > maxw) { maxw = w; arg = t; }
        }
        if (maxw <= eps) {
            if (cert) cert_node(cert, box.b, dim, R_SURV);
            rcount[R_SURV]++;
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
            if (cert) cert_node(cert, box.b, dim, R_SURV);
            rcount[R_SURV]++;
            (*survivors)++;
            if (g_dump) printf("BOX-DEGENERATE\n");
            continue;
        }
        Box b1 = box, b2 = box;
        b1.b[arg].hi = mid;
        b2.b[arg].lo = mid;
        if (cert) cert_node(cert, box.b, dim, R_SPLIT);
        rcount[R_SPLIT]++;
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

static long g_rtotal[NREASONS];

static int mode_search(const char *in, int nc, int *target, int cap, int eps_bits,
                       int forbid_unit, int extra_count, int threads, long maxcases,
                       const char *cert_path, const char *reasons_path) {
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
    FILE *cert = NULL;
    if (cert_path) {
        cert = fopen(cert_path, "w");
        if (!cert) { perror(cert_path); return 1; }
        fprintf(cert, "#CERT v1 nc=%d n=%d target=", nc, nitems);
        for (int t = 0; t < nc; t++) fprintf(cert, "%s%d", t ? "," : "", target[t]);
        fprintf(cert, " cap=%d eps=%d forbid=%d extra=%d\n", cap, eps_bits, forbid_unit, extra_count);
        if (threads > 1) { printf("cert: forcing threads=1 for a deterministic transcript\n"); threads = 1; }
    }
    FILE *rsum = NULL;
    if (reasons_path) {
        rsum = fopen(reasons_path, "w");
        if (!rsum) { perror(reasons_path); return 1; }
    }
    for (int t = 0; t < NREASONS; t++) g_rtotal[t] = 0;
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
        if (cert) {
            fprintf(cert, "CASE %ld", c);
            for (int t = 0; t < nitems; t++) {
                int idx = cases[c * nitems + t];
                int q = idx / 2, sb = idx % 2;
                fprintf(cert, " %d %d %d", q / nc, q % nc, sb ? 1 : -1);
            }
            fprintf(cert, "\n");
        }
        long rcount[NREASONS] = {0};
        int surv, capped;
        int nodes = bb_case(&cx, &surv, &capped, cert, rcount);
        tot_nodes += nodes;
        if (cert) fprintf(cert, "END %ld nodes=%d surv=%d capped=%d\n", c, nodes, surv, capped);
        if (rsum) {
            #pragma omp critical
            {
                fprintf(rsum, "R %ld %d %d %d", c, nodes, surv, capped);
                for (int q = 0; q < NREASONS; q++) {
                    g_rtotal[q] += rcount[q];
                    if (rcount[q]) fprintf(rsum, " %s=%ld", RN[q], rcount[q]);
                }
                fprintf(rsum, "\n");
            }
        }
        if (capped) { caps++; _Pragma("omp critical") printf("CAP case=%ld nodes=%d\n", c, nodes); }
        if (surv > 0) {
            surv_cases++;
            #pragma omp critical
            printf("SURVIVOR case=%ld survivors=%d nodes=%d\n", c, surv, nodes);
        }
    }
    double el = omp_get_wtime() - t0;
    printf("SUMMARY cases=%ld nodes=%ld capped=%ld survivor_cases=%ld threads=%d "
           "cap=%d eps_bits=%d elapsed=%.1fs\n",
           ncases, tot_nodes, caps, surv_cases, threads, cap, eps_bits, el);
    if (rsum) {
        printf("REASONS");
        for (int q = 0; q < NREASONS; q++) if (g_rtotal[q]) printf(" %s=%ld", RN[q], g_rtotal[q]);
        printf("\n");
        fprintf(rsum, "TOTAL nodes=%ld", tot_nodes);
        for (int q = 0; q < NREASONS; q++) if (g_rtotal[q]) fprintf(rsum, " %s=%ld", RN[q], g_rtotal[q]);
        fprintf(rsum, "\n");
        fclose(rsum);
    }
    if (cert) fclose(cert);
    free(cases); free(a);
    return (caps == 0 && surv_cases == 0) ? 0 : 2;
}

static void usage(void) {
    fprintf(stderr,
        "usage:\n"
        "  lensc_audit dedup  <nc> <cases.txt> <out.txt>\n"
        "  lensc_audit search <cases.txt> <nc> t0 .. t(nc-1) <cap> <eps_bits>"
        " <forbid 0|1> <extra|-1> <threads> <maxcases|0> [cert_out [reasons_out]]\n");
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
        const char *cert = pos < argc ? argv[pos++] : NULL;
        const char *reasons = pos < argc ? argv[pos++] : NULL;
        if (cert && !strcmp(cert, "-")) cert = NULL;
        if (reasons && !strcmp(reasons, "-")) reasons = NULL;
        return mode_search(in, nc, target, cap, eps, forbid, extra, threads, maxcases, cert, reasons);
    }
    usage();
    return 1;
}
