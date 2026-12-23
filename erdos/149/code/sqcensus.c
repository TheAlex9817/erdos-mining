/* sqcensus.c - exact strong chromatic index / strong-clique number of small graphs.
 *
 * Input : graph6 lines on stdin (geng output).
 * Output: lines "graph6 chi=.. omega=.. n=.. m=.." for graphs that reach the
 *         reporting threshold, plus a summary on stderr.
 *
 * Modes
 *   --exact            compute exact chi and omega for every graph
 *   --census T         greedy DSATUR upper bound; exact chi only when the bound
 *                      is >= T (an upper bound < T already proves chi < T)
 *   --decide K         test K-colourability; report every graph that fails
 *
 * Two independent exact chromatic-number engines:
 *   --method dsatur    DSATUR branch and bound
 *   --method mis       colour classes as maximal independent sets (Bron-Kerbosch
 *                      on the complement), a different search space
 * Both use the exact clique number as lower bound.
 *
 * Limits: n <= 32, m <= 64 edges.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

typedef unsigned long long u64;

#define MAXV 33
#define MAXE 64

static int n, m;
static u64 vadj[MAXV];
static int eu[MAXE], ev[MAXE];
static u64 eadj[MAXE];

static long long ngraphs;
static long long hist_chi[128], hist_om[128];
static long long hist_ub[128];
static long long n_exact_calls;

static int g6_parse(const char *s)
{
    const unsigned char *p = (const unsigned char *)s;
    if (*p < '?' || *p > '~' || *p == '~') return -1;
    n = *p++ - 63;
    if (n < 0 || n > 32) return -1;
    memset(vadj, 0, sizeof vadj);
    int val = 0, have = 0;
    for (int j = 1; j < n; j++)
        for (int i = 0; i < j; i++) {
            if (!have) {
                if (*p < '?' || *p > '~') return -1;
                val = *p++ - 63;
                have = 6;
            }
            int b = (val >> (have - 1)) & 1;
            have--;
            if (b) { vadj[i] |= 1ULL << j; vadj[j] |= 1ULL << i; }
        }
    for (int i = 0; i < n; i++) vadj[i] |= 1ULL << i;
    return 0;
}

static void build_edges(void)
{
    m = 0;
    for (int i = 0; i < n; i++)
        for (int j = i + 1; j < n; j++)
            if (vadj[i] >> j & 1) { eu[m] = i; ev[m] = j; m++; }
    for (int e = 0; e < m; e++) {
        u64 reach = vadj[eu[e]] | vadj[ev[e]];
        eadj[e] = 0;
        for (int f = 0; f < m; f++)
            if (f != e && ((reach >> eu[f] & 1) || (reach >> ev[f] & 1)))
                eadj[e] |= 1ULL << f;
    }
}

static inline int popcount(u64 x) { return __builtin_popcountll(x); }

/* ------------------- exact maximum clique ------------------- */

static u64 clique_adj[MAXE];
static int clique_best;

static void expand(u64 rsize, u64 P)
{
    if (P == 0) {
        if ((int)rsize > clique_best) clique_best = (int)rsize;
        return;
    }
    u64 U = P;
    int color_of[MAXE], order[MAXE], norder = 0, colmax = 0;
    u64 processed = 0;
    while (U) {
        int v = __builtin_ctzll(U);
        U &= U - 1;
        u64 used = 0, nb = clique_adj[v] & processed;
        for (int k = 0; k < norder; k++) {
            int w = order[k];
            if (nb >> w & 1) used |= 1ULL << color_of[w];
        }
        int c = 0;
        while (used >> c & 1) c++;
        color_of[v] = c;
        order[norder++] = v;
        processed |= 1ULL << v;
        if (c + 1 > colmax) colmax = c + 1;
    }
    if ((int)rsize + colmax <= clique_best) return;
    int start[MAXE + 1], sorted[MAXE];
    for (int c = 0; c <= colmax; c++) start[c] = 0;
    for (int k = 0; k < norder; k++) start[color_of[order[k]] + 1]++;
    for (int c = 0; c < colmax; c++) start[c + 1] += start[c];
    for (int k = 0; k < norder; k++) { int v = order[k]; sorted[start[color_of[v]]++] = v; }
    for (int k = norder - 1; k >= 0; k--) {
        int v = sorted[k];
        if ((int)rsize + color_of[v] + 1 <= clique_best) return;
        expand(rsize + 1, P & clique_adj[v]);
        P &= ~(1ULL << v);
    }
}

static int max_clique(void)
{
    memcpy(clique_adj, eadj, sizeof(u64) * m);
    clique_best = m ? 1 : 0;
    if (m) expand(0, (1ULL << m) - 1);
    return clique_best;
}

/* ------------------- DSATUR exact chromatic number ------------------- */

static int ds_best, ds_lb;
static int ds_col[MAXE];
static u64 ds_sat[MAXE];
static int ds_cnt[MAXE][MAXE];

static int ds_greedy_ub(void)
{
    int col[MAXE];
    u64 sat[MAXE];
    for (int i = 0; i < m; i++) { col[i] = -1; sat[i] = 0; }
    int k = 0;
    for (int step = 0; step < m; step++) {
        int v = -1, bs = -1, bd = -1;
        for (int i = 0; i < m; i++) if (col[i] < 0) {
            int s = popcount(sat[i]);
            int d = popcount(eadj[i]);
            if (s > bs || (s == bs && d > bd)) { v = i; bs = s; bd = d; }
        }
        int c = 0;
        while (sat[v] >> c & 1) c++;
        col[v] = c;
        if (c + 1 > k) k = c + 1;
        u64 nb = eadj[v];
        while (nb) {
            int w = __builtin_ctzll(nb); nb &= nb - 1;
            if (col[w] < 0) sat[w] |= 1ULL << c;
        }
    }
    return k;
}

static void ds_assign(int v, int c)
{
    ds_col[v] = c;
    u64 nb = eadj[v];
    while (nb) {
        int w = __builtin_ctzll(nb); nb &= nb - 1;
        if (ds_col[w] < 0 && ds_cnt[w][c]++ == 0) ds_sat[w] |= 1ULL << c;
    }
}

static void ds_unassign(int v, int c)
{
    u64 nb = eadj[v];
    while (nb) {
        int w = __builtin_ctzll(nb); nb &= nb - 1;
        if (ds_col[w] < 0 && --ds_cnt[w][c] == 0) ds_sat[w] &= ~(1ULL << c);
    }
    ds_col[v] = -1;
}

static void ds_rec(int colored, int kused)
{
    if (ds_best <= ds_lb) return;
    if (colored == m) { if (kused < ds_best) ds_best = kused; return; }
    int v = -1, bs = -1, bd = -1;
    for (int i = 0; i < m; i++) if (ds_col[i] < 0) {
        int s = popcount(ds_sat[i]);
        int d = popcount(eadj[i]);
        if (s > bs || (s == bs && d > bd)) { v = i; bs = s; bd = d; }
    }
    for (int c = 0; c < kused; c++) {
        if (ds_sat[v] >> c & 1) continue;
        ds_assign(v, c);
        ds_rec(colored + 1, kused);
        ds_unassign(v, c);
        if (ds_best <= ds_lb) return;
    }
    if (kused + 1 < ds_best) {
        ds_assign(v, kused);
        ds_rec(colored + 1, kused + 1);
        ds_unassign(v, kused);
    }
}

static int chromatic_dsatur(int lb)
{
    if (m == 0) return 0;
    ds_lb = lb;
    ds_best = ds_greedy_ub();
    if (ds_best <= ds_lb) return ds_best;
    n_exact_calls++;
    for (int i = 0; i < m; i++) { ds_col[i] = -1; ds_sat[i] = 0; }
    memset(ds_cnt, 0, sizeof(int) * m * m);
    ds_rec(0, 0);
    return ds_best;
}

/* --------------- exact chromatic number via maximal independent sets ---------------- */

static int mis_best;
static u64 comp_adj[MAXE];
static int mis_stop; /* set when mis_best == lower bound */

static void color_mis(int k, u64 U);

static void bk(u64 R, u64 P, u64 X, int k, u64 U)
{
    if (mis_stop) return;
    if (!P && !X) {
        /* R is a maximal independent set in U containing the pivot vertex */
        u64 U2 = U & ~R;
        if (!U2) { if (k + 1 < mis_best) mis_best = k + 1; if (mis_best <= ds_lb) mis_stop = 1; return; }
        if (k + 1 < mis_best) color_mis(k + 1, U2);
        return;
    }
    /* pivot: maximise |P & comp[p]| over p in P|X */
    int p = -1, bscore = -1;
    u64 cand = P;
    while (cand) {
        int u = __builtin_ctzll(cand); cand &= cand - 1;
        int s = popcount(P & comp_adj[u]);
        if (s > bscore) { bscore = s; p = u; }
    }
    cand = X;
    while (cand) {
        int u = __builtin_ctzll(cand); cand &= cand - 1;
        int s = popcount(P & comp_adj[u]);
        if (s > bscore) { bscore = s; p = u; }
    }
    u64 branch = p >= 0 ? (P & ~comp_adj[p]) : P;
    while (branch) {
        int u = __builtin_ctzll(branch); branch &= branch - 1;
        bk(R | (1ULL << u), P & comp_adj[u], X & comp_adj[u], k, U);
        P &= ~(1ULL << u);
        X |= 1ULL << u;
        if (mis_stop) return;
    }
}

static void color_mis(int k, u64 U)
{
    if (mis_stop) return;
    if (k >= mis_best) return;
    int v = __builtin_ctzll(U);
    u64 P = comp_adj[v] & U;
    bk(1ULL << v, P, 0, k, U);
}

static int chromatic_mis(int lb)
{
    if (m == 0) return 0;
    ds_lb = lb;
    mis_best = ds_greedy_ub();
    if (mis_best <= ds_lb) return mis_best;
    n_exact_calls++;
    mis_stop = 0;
    u64 full = m == 64 ? ~0ULL : ((1ULL << m) - 1);
    for (int i = 0; i < m; i++) comp_adj[i] = full & ~eadj[i] & ~(1ULL << i);
    color_mis(0, full);
    return mis_best;
}

/* ------------------------- decision k-colourability ------------------------- */

static int decide_best, decide_k;
static int dc_col[MAXE];
static u64 dc_sat[MAXE];
static int dc_cnt[MAXE][MAXE];

static void dc_assign(int v, int c)
{
    dc_col[v] = c;
    u64 nb = eadj[v];
    while (nb) {
        int w = __builtin_ctzll(nb); nb &= nb - 1;
        if (dc_col[w] < 0 && dc_cnt[w][c]++ == 0) dc_sat[w] |= 1ULL << c;
    }
}

static void dc_unassign(int v, int c)
{
    u64 nb = eadj[v];
    while (nb) {
        int w = __builtin_ctzll(nb); nb &= nb - 1;
        if (dc_col[w] < 0 && --dc_cnt[w][c] == 0) dc_sat[w] &= ~(1ULL << c);
    }
    dc_col[v] = -1;
}

static int dc_rec(int colored, int kused)
{
    if (colored == m) return 1;
    int v = -1, bs = -1, bd = -1;
    for (int i = 0; i < m; i++) if (dc_col[i] < 0) {
        int s = popcount(dc_sat[i]);
        int d = popcount(eadj[i]);
        if (s > bs || (s == bs && d > bd)) { v = i; bs = s; bd = d; }
    }
    for (int c = 0; c < kused; c++) {
        if (dc_sat[v] >> c & 1) continue;
        dc_assign(v, c);
        if (dc_rec(colored + 1, kused)) return 1;
        dc_unassign(v, c);
    }
    if (kused + 1 <= decide_k) {
        dc_assign(v, kused);
        if (dc_rec(colored + 1, kused + 1)) return 1;
        dc_unassign(v, kused);
    }
    return 0;
}

static int k_colourable(int k)
{
    if (m == 0) return 1;
    if (ds_greedy_ub() <= k) return 1;
    decide_k = k;
    for (int i = 0; i < m; i++) { dc_col[i] = -1; dc_sat[i] = 0; }
    memset(dc_cnt, 0, sizeof(int) * m * m);
    return dc_rec(0, 0);
}

/* ---------------------------------- main ---------------------------------- */

int main(int argc, char **argv)
{
    int mode_exact = 0, census_T = -1, decide_K = -1, min_report = 0;
    int method_mis = 0;
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "--exact")) mode_exact = 1;
        else if (!strcmp(argv[i], "--census")) census_T = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--decide")) decide_K = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--min-report")) min_report = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--method")) method_mis = !strcmp(argv[++i], "mis");
        else { fprintf(stderr, "unknown option %s\n", argv[i]); return 2; }
    }
    char line[1024];
    while (fgets(line, sizeof line, stdin)) {
        char *s = line;
        while (*s == ' ' || *s == '\t') s++;
        char *end = s + strlen(s);
        while (end > s && (end[-1] == '\n' || end[-1] == '\r' || end[-1] == ' ')) *--end = 0;
        if (*s == 0 || *s == '#') continue;
        if (g6_parse(s) < 0) { fprintf(stderr, "parse error: %s\n", s); return 2; }
        build_edges();
        ngraphs++;
        if (decide_K >= 0) {
            int ok = k_colourable(decide_K);
            if (!ok) printf("%s NOT-%d-colourable n=%d m=%d\n", s, decide_K, n, m);
            continue;
        }
        int om = max_clique();
        int ub = ds_greedy_ub();
        hist_ub[ub]++;
        hist_om[om]++;
        int chi;
        if (mode_exact || (census_T >= 0 && ub >= census_T)) {
            chi = method_mis ? chromatic_mis(om) : chromatic_dsatur(om);
            hist_chi[chi]++;
            if (chi >= min_report)
                printf("%s chi=%d omega=%d n=%d m=%d\n", s, chi, om, n, m);
        } else {
            if (ub >= min_report)
                printf("%s ub=%d omega=%d n=%d m=%d\n", s, ub, om, n, m);
        }
    }
    fprintf(stderr, "graphs=%lld exact_calls=%lld\n", ngraphs, n_exact_calls);
    fprintf(stderr, "greedy_ub histogram:");
    for (int i = 0; i < 128; i++) if (hist_ub[i]) fprintf(stderr, " %d:%lld", i, hist_ub[i]);
    fprintf(stderr, "\nomega histogram:");
    for (int i = 0; i < 128; i++) if (hist_om[i]) fprintf(stderr, " %d:%lld", i, hist_om[i]);
    fprintf(stderr, "\nexact chi histogram:");
    for (int i = 0; i < 128; i++) if (hist_chi[i]) fprintf(stderr, " %d:%lld", i, hist_chi[i]);
    fprintf(stderr, "\n");
    return 0;
}
