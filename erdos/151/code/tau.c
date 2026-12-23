/*
 * tau.c -- exact clique-transversal number and exact clique/independence
 * numbers for small graphs, plus graph6 I/O.
 *
 * Method
 * ------
 * tau(G) is the minimum hitting set of the family of maximal cliques of G
 * with >= 2 vertices.  The cliques are enumerated with Bron-Kerbosch with a
 * pivot, then the minimum hitting set is found by branch and bound: branch
 * on an unhit clique of minimum size, lower bound by a greedy packing of
 * pairwise disjoint unhit cliques.  Everything is exact; there are no
 * heuristics and no time limits.
 */
#include "tau.h"

/* ------------------------------------------------------------------ */
/* graph6                                                             */
/* ------------------------------------------------------------------ */

static int g6_val(int c) { return c - 63; }

int g6_parse(const char *s, Graph *g)
{
    const unsigned char *p = (const unsigned char *)s;
    if (!*p) return 0;
    long n;
    if (p[0] == 126) {
        if (!p[1] || !p[2]) return 0;
        n = ((long)g6_val(p[1]) << 12) | ((long)g6_val(p[2]) << 6) | g6_val(p[3]);
        p += 4;
    } else {
        n = g6_val(p[0]);
        p += 1;
    }
    if (n < 0 || n > MAXN) return 0;
    memset(g, 0, sizeof *g);
    g->n = (int)n;
    int bit = 0, cur = 0, have = 0;
    for (int j = 1; j < g->n; j++) {
        for (int i = 0; i < j; i++) {
            if (!have) { cur = g6_val(*p++); have = 6; }
            int b = (cur >> (5 - bit)) & 1;
            if (b) { g->adj[i] |= 1ULL << j; g->adj[j] |= 1ULL << i; }
            bit++;
            if (bit == 6) { bit = 0; have = 0; }
        }
    }
    return 1;
}

void g6_print(const Graph *g, char *out)
{
    char *q = out;
    if (g->n > 62) { *q++ = 126; *q++ = (char)(63 + (g->n >> 12)); *q++ = (char)(63 + ((g->n >> 6) & 63)); *q++ = (char)(63 + (g->n & 63)); }
    else *q++ = (char)(63 + g->n);
    int cur = 0, cnt = 0;
    for (int j = 1; j < g->n; j++)
        for (int i = 0; i < j; i++) {
            cur = (cur << 1) | (int)((g->adj[i] >> j) & 1);
            if (++cnt == 6) { *q++ = (char)(63 + cur); cur = 0; cnt = 0; }
        }
    if (cnt) { cur <<= (6 - cnt); *q++ = (char)(63 + cur); }
    *q = 0;
}

/* ------------------------------------------------------------------ */
/* maximal cliques, Bron-Kerbosch with pivot                           */
/* ------------------------------------------------------------------ */

static _Thread_local uint64_t *bk_out;
static _Thread_local int bk_cap, bk_cnt, bk_overflow;

static void bk_rec(const Graph *g, uint64_t R, uint64_t P, uint64_t X)
{
    if (!P && !X) {
        if (pc64(R) >= 2) {
            if (bk_cnt >= bk_cap) { bk_overflow = 1; return; }
            bk_out[bk_cnt++] = R;
        }
        return;
    }
    uint64_t px = P | X;
    int piv = -1, best = -1;
    while (px) {
        int u = __builtin_ctzll(px);
        px &= px - 1;
        int c = pc64(P & g->adj[u]);
        if (c > best) { best = c; piv = u; }
    }
    uint64_t ext = P & ~g->adj[piv];
    while (ext) {
        int v = __builtin_ctzll(ext);
        ext &= ext - 1;
        bk_rec(g, R | (1ULL << v), P & g->adj[v], X & g->adj[v]);
        P &= ~(1ULL << v);
        X |= 1ULL << v;
    }
}

int maximal_cliques(const Graph *g, uint64_t *cl, int cap)
{
    bk_out = cl;
    bk_cap = cap;
    bk_cnt = 0;
    bk_overflow = 0;
    bk_rec(g, 0, g->n == 64 ? ~0ULL : ((1ULL << g->n) - 1), 0);
    if (bk_overflow) { fprintf(stderr, "maximal_cliques: capacity %d exceeded\n", cap); exit(2); }
    return bk_cnt;
}

/* ------------------------------------------------------------------ */
/* minimum hitting set of the maximal cliques                          */
/* ------------------------------------------------------------------ */

static _Thread_local const uint64_t *hs_cl;
static _Thread_local int hs_ncl;
static _Thread_local int hs_best;

static void hs_rec(int chosen, uint64_t hit)
{
    if (chosen >= hs_best) return;
    int bi = -1, bs = 1 << 30;
    for (int i = 0; i < hs_ncl; i++)
        if (!(hs_cl[i] & hit)) {
            int s = pc64(hs_cl[i]);
            if (s < bs) { bs = s; bi = i; if (s == 1) break; }
        }
    if (bi < 0) { hs_best = chosen; return; }
    /* lower bound: greedy packing of pairwise disjoint unhit cliques */
    int lb = 0;
    uint64_t used = 0;
    for (int i = 0; i < hs_ncl; i++)
        if (!(hs_cl[i] & hit) && !(hs_cl[i] & used)) { lb++; used |= hs_cl[i]; }
    if (chosen + lb >= hs_best) return;
    uint64_t C = hs_cl[bi];
    while (C) {
        int v = __builtin_ctzll(C);
        C &= C - 1;
        hs_rec(chosen + 1, hit | (1ULL << v));
    }
}

/* cap for the clique array: Moon-Moser 3^(n/3) <= 3^21 for n = 64 */
#define CL_CAP (1 << 18)

static int tau_impl(const Graph *g, int limit)
{
    static _Thread_local uint64_t cl[CL_CAP];
    int ncl = maximal_cliques(g, cl, CL_CAP);
    hs_cl = cl;
    hs_ncl = ncl;
    hs_best = limit;
    hs_rec(0, 0);
    return hs_best;
}

int tau_exact(const Graph *g) { return tau_impl(g, g->n + 1); }

int tau_le(const Graph *g, int k)
{
    if (k < 0) return 0;
    return tau_impl(g, k + 1) <= k;
}

/* ------------------------------------------------------------------ */
/* maximum clique (Tomita-style colouring bound)                      */
/* ------------------------------------------------------------------ */

static _Thread_local int mc_best;

static void mc_rec(const Graph *g, int size, uint64_t P)
{
    if (!P) { if (size > mc_best) mc_best = size; return; }
    int verts[MAXN], colr[MAXN], nv = 0;
    uint64_t U = P;
    int c = 0;
    while (U) {
        c++;
        uint64_t avail = U;
        while (avail) {
            int v = __builtin_ctzll(avail);
            avail &= avail - 1;
            verts[nv] = v;
            colr[nv] = c;
            nv++;
            U &= ~(1ULL << v);
            avail &= ~g->adj[v];
        }
    }
    for (int i = nv - 1; i >= 0; i--) {
        if (size + colr[i] <= mc_best) return;
        int v = verts[i];
        mc_rec(g, size + 1, P & g->adj[v]);
        P &= ~(1ULL << v);
    }
}

int omega_exact(const Graph *g)
{
    mc_best = 0;
    mc_rec(g, 0, g->n == 64 ? ~0ULL : ((1ULL << g->n) - 1));
    return mc_best;
}

int alpha_exact(const Graph *g)
{
    Graph h = *g;
    for (int i = 0; i < h.n; i++) h.adj[i] = ((h.n == 64 ? ~0ULL : ((1ULL << h.n) - 1)) & ~h.adj[i]) & ~(1ULL << i);
    return omega_exact(&h);
}

int H_of(int n)
{
    /* R3[k] = R(3,k) for k <= 9; R(3,10) is unknown (40..42). */
    static const int R3[11] = {0, 1, 3, 6, 9, 14, 18, 23, 28, 36, 1 << 30};
    if (n >= 40) return -1;
    int h = 0;
    for (int k = 1; k <= 10; k++)
        if (R3[k] <= n) h = k;
    return h;
}
