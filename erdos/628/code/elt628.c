/*
 * elt628.c -- exhaustive small-graph scanner for Erdos problem #628
 *             (Erdos-Lovasz Tihany conjecture).
 *
 * Reads graph6 records (one per line, as produced by nauty's geng)
 * from stdin and works in one of two modes:
 *
 *   --mode elt   Erdos-Lovasz-Tihany check.
 *                For a graph G with chi(G)=k and omega(G)<k, and for
 *                every pair (a,b), a,b>=2, a+b=k+1, search for a
 *                vertex subset S with chi(G[S])>=a and
 *                chi(G[V\S])>=b.  Since the property is symmetric in
 *                (a,b) only the pairs a<=b are checked (this is
 *                complete: (a,b) and (b,a) are the same statement
 *                with S replaced by V\S).
 *
 *   --mode dc    Double-critical census.
 *                A connected k-chromatic graph is double-critical if
 *                chi(G-x-y)=k-2 for every edge xy.  Every such graph
 *                is listed on stdout.  Complete graphs K_k are
 *                trivially double-critical and are listed too.
 *
 * Certificate stream (stdout):
 *   elt mode: one line  "<graph6> <a> <b> <S-hex>"  per checked pair
 *             (only when the pair is emitted, see --cert-mod/--cert-res)
 *   dc mode : one line  "DC <graph6> <k> <n> <m>"   per double-critical graph
 *
 * Aggregate counters go to the file given by --summary (or stderr).
 *
 * Exit status: 0 = scan finished; 2 = a FAILURE was found (a graph
 * with omega<chi for which some pair had no witness); 1 = bad input.
 *
 * Build: gcc -O2 -march=native -o elt628 elt628.c
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define MAXN 20
#define MAXDP 13 /* subset DP is used only for n <= MAXDP */

static int n;
static uint32_t adjm[MAXN];
static uint64_t graph_index = 0;

/* ------------------------------------------------------------------ */
/* graph6 decoding                                                     */
/* ------------------------------------------------------------------ */

/* Decode one graph6 record. Returns 0 on success, -1 on malformed
 * input, -2 when n exceeds MAXN. */
static int parse_graph6(const char *s)
{
    const unsigned char *p = (const unsigned char *)s;
    if (*p == '\0' || *p == '>')
        return -1;
    int nn = (int)*p - 63;
    p++;
    if (nn < 0 || nn > MAXN)
        return -2;
    n = nn;
    for (int i = 0; i < n; i++)
        adjm[i] = 0;
    int k = 0;
    uint32_t cur = 0;
    for (int j = 0; j < n; j++) {
        for (int i = 0; i < j; i++) {
            if (k == 0) {
                cur = (uint32_t)(*p) - 63u;
                p++;
                k = 6;
            }
            int bit = (int)((cur >> (k - 1)) & 1u);
            k--;
            if (bit) {
                adjm[i] |= 1u << j;
                adjm[j] |= 1u << i;
            }
        }
    }
    return 0;
}

/* ------------------------------------------------------------------ */
/* exact chromatic number of an induced subgraph                       */
/* ------------------------------------------------------------------ */

static int ordv[MAXN]; /* vertex order, by non-increasing degree in S */
static int colv[MAXN]; /* color of the vertex at each position       */

static int greedy_upper(uint32_t S)
{
    int m = 0;
    for (uint32_t T = S; T; T &= T - 1)
        ordv[m++] = __builtin_ctz(T);
    /* insertion sort by degree in S, descending */
    for (int i = 1; i < m; i++) {
        int v = ordv[i], d = __builtin_popcount(adjm[v] & S), j = i - 1;
        while (j >= 0 && __builtin_popcount(adjm[ordv[j]] & S) < d) {
            ordv[j + 1] = ordv[j];
            j--;
        }
        ordv[j + 1] = v;
    }
    int colors = 0;
    int used[MAXN];
    for (int i = 0; i < m; i++) {
        int v = ordv[i];
        for (int c = 0; c < colors; c++)
            used[c] = 0;
        for (int i2 = 0; i2 < i; i2++)
            if ((adjm[v] >> ordv[i2]) & 1u)
                used[colv[i2]] = 1;
        int c = 0;
        while (c < colors && used[c])
            c++;
        if (c == colors)
            colors++;
        colv[i] = c;
    }
    return colors;
}

static int cb_rec(int pos, int m, int k)
{
    if (pos == m)
        return 1;
    int u = ordv[pos];
    int maxused = -1;
    for (int i = 0; i < pos; i++)
        if (colv[i] > maxused)
            maxused = colv[i];
    int lim = maxused + 2;
    if (lim > k)
        lim = k;
    for (int c = 0; c < lim; c++) {
        int ok = 1;
        for (int i = 0; i < pos; i++) {
            if (colv[i] == c && ((adjm[u] >> ordv[i]) & 1u)) {
                ok = 0;
                break;
            }
        }
        if (!ok)
            continue;
        colv[pos] = c;
        if (cb_rec(pos + 1, m, k))
            return 1;
    }
    return 0;
}

static int colorable(uint32_t S, int k)
{
    int m = 0;
    for (uint32_t T = S; T; T &= T - 1)
        ordv[m++] = __builtin_ctz(T);
    for (int i = 1; i < m; i++) {
        int v = ordv[i], d = __builtin_popcount(adjm[v] & S), j = i - 1;
        while (j >= 0 && __builtin_popcount(adjm[ordv[j]] & S) < d) {
            ordv[j + 1] = ordv[j];
            j--;
        }
        ordv[j + 1] = v;
    }
    return cb_rec(0, m, k);
}

static int mc_best;
static uint32_t mc_P0;

static void mc_rec(uint32_t R, uint32_t P)
{
    int nr = __builtin_popcount(R), np = __builtin_popcount(P);
    if (nr > mc_best)
        mc_best = nr;
    if (nr + np <= mc_best)
        return;
    while (P) {
        if (nr + __builtin_popcount(P) <= mc_best)
            return;
        int v = __builtin_ctz(P);
        P &= ~(1u << v);
        mc_rec(R | (1u << v), P & adjm[v]);
    }
}

static int max_clique(uint32_t S)
{
    mc_best = 0;
    mc_P0 = S;
    mc_rec(0, S);
    return mc_best;
}

static int chi_exact(uint32_t S)
{
    if (!S)
        return 0;
    int lb = max_clique(S);
    int ub = greedy_upper(S);
    if (lb >= ub)
        return ub;
    for (int k = lb; k < ub; k++)
        if (colorable(S, k))
            return k;
    return ub;
}

/* ------------------------------------------------------------------ */
/* memoised chromatic numbers over all subsets (ELT mode, n<=MAXDP)    */
/* ------------------------------------------------------------------ */

static int chi_tab[1 << MAXDP];
static uint32_t gen_tab[1 << MAXDP];
static uint32_t cur_gen = 0;

static int chi_mask(uint32_t S)
{
    if (!S)
        return 0;
    if (gen_tab[S] == cur_gen)
        return chi_tab[S];
    int c = chi_exact(S);
    gen_tab[S] = cur_gen;
    chi_tab[S] = c;
    return c;
}

/* ------------------------------------------------------------------ */
/* aggregation                                                        */
/* ------------------------------------------------------------------ */

typedef struct {
    uint64_t total;      /* graphs with this n and chi                     */
    uint64_t nonperfect; /* graphs with omega < chi                       */
    uint64_t pairs;      /* (graph,pair) checks                           */
    uint64_t witnessed;  /* pairs with a witness                          */
    uint64_t failed;     /* pairs without a witness  (must stay 0)        */
} cell_t;

static cell_t agg[MAXN + 1][MAXN + 1];

static FILE *summary_fp;
static uint64_t cert_mod = 1, cert_res = 0;
static int force_pairs = 0; /* --force: check pairs even when chi == omega */

static int emit_cert(uint64_t idx)
{
    if (cert_mod == 1)
        return 1;
    return (idx % cert_mod) == cert_res;
}

/* ------------------------------------------------------------------ */
/* ELT check for the current graph                                     */
/* ------------------------------------------------------------------ */

static int do_elt(const char *g6)
{
    uint32_t full = (n >= 32) ? 0xffffffffu : ((1u << n) - 1u);
    int chi = chi_exact(full);
    int om = max_clique(full);
    agg[n][chi].total++;
    if (chi <= om && !force_pairs)
        return 0;
    if (chi > om)
        agg[n][chi].nonperfect++;
    if (n > MAXDP) {
        fprintf(stderr, "n=%d exceeds DP limit in elt mode\n", n);
        exit(1);
    }
    cur_gen++;
    for (int a = 2; a <= chi - 1; a++) {
        int b = chi + 1 - a;
        if (a > b)
            break;
        agg[n][chi].pairs++;
        int found = 0;
        uint32_t wit = 0;
        for (uint32_t S = 0; S <= full; S++) {
            if (chi_mask(S) >= a && chi_mask(full & ~S) >= b) {
                found = 1;
                wit = S;
                break;
            }
        }
        if (!found) {
            agg[n][chi].failed++;
            printf("FAIL %s a=%d b=%d\n", g6, a, b);
            fflush(stdout);
        } else {
            agg[n][chi].witnessed++;
            if (emit_cert(graph_index))
                printf("%s %d %d %x\n", g6, a, b, wit);
        }
    }
    return 0;
}

/* ------------------------------------------------------------------ */
/* double-critical census for the current graph                        */
/* ------------------------------------------------------------------ */

static int connected(uint32_t S)
{
    uint32_t seen = 0, frontier = 1u & S;
    if (!frontier)
        return 0;
    seen = frontier;
    while (frontier) {
        uint32_t next = 0;
        for (uint32_t f = frontier; f; f &= f - 1) {
            int v = __builtin_ctz(f);
            next |= adjm[v] & S & ~seen;
        }
        seen |= next;
        frontier = next;
    }
    return seen == S;
}

static int do_dc(const char *g6)
{
    uint32_t full = (1u << n) - 1u;
    int m = 0;
    for (int i = 0; i < n; i++)
        m += __builtin_popcount(adjm[i]);
    m /= 2;
    int k = chi_exact(full);
    if (k <= 1)
        return 0;
    if (!connected(full))
        return 0;
    if (m == n * (n - 1) / 2) {
        /* K_k : double-critical, chi = n */
        printf("DC %s %d %d %d\n", g6, k, n, m);
        return 0;
    }
    for (int x = 0; x < n; x++) {
        for (int y = x + 1; y < n; y++) {
            if (!((adjm[x] >> y) & 1u))
                continue;
            uint32_t R = full & ~(1u << x) & ~(1u << y);
            if (chi_exact(R) != k - 2)
                return 0;
        }
    }
    printf("DC %s %d %d %d\n", g6, k, n, m);
    return 0;
}

/* ------------------------------------------------------------------ */

static void write_summary(void)
{
    for (int nn = 2; nn <= MAXN; nn++)
        for (int k = 1; k <= nn; k++) {
            cell_t *c = &agg[nn][k];
            if (!c->total)
                continue;
            fprintf(summary_fp,
                    "n=%2d chi=%2d graphs=%10llu nonperfect=%10llu "
                    "pairs=%10llu witnessed=%10llu failed=%llu\n",
                    nn, k, (unsigned long long)c->total,
                    (unsigned long long)c->nonperfect,
                    (unsigned long long)c->pairs,
                    (unsigned long long)c->witnessed,
                    (unsigned long long)c->failed);
        }
}

int main(int argc, char **argv)
{
    const char *mode = NULL;
    const char *summary_path = NULL;
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "--mode") && i + 1 < argc)
            mode = argv[++i];
        else if (!strcmp(argv[i], "--summary") && i + 1 < argc)
            summary_path = argv[++i];
        else if (!strcmp(argv[i], "--cert-mod") && i + 1 < argc)
            cert_mod = strtoull(argv[++i], NULL, 10);
        else if (!strcmp(argv[i], "--cert-res") && i + 1 < argc)
            cert_res = strtoull(argv[++i], NULL, 10);
        else if (!strcmp(argv[i], "--force"))
            force_pairs = 1;
        else {
            fprintf(stderr, "unknown argument: %s\n", argv[i]);
            return 1;
        }
    }
    if (!mode) {
        fprintf(stderr, "usage: %s --mode elt|dc [--summary FILE] "
                        "[--cert-mod M --cert-res R]\n", argv[0]);
        return 1;
    }
    summary_fp = stderr;
    if (summary_path) {
        summary_fp = fopen(summary_path, "w");
        if (!summary_fp) {
            perror("fopen summary");
            return 1;
        }
    }
    char line[512];
    while (fgets(line, sizeof line, stdin)) {
        size_t len = strlen(line);
        while (len && (line[len - 1] == '\n' || line[len - 1] == '\r'))
            line[--len] = '\0';
        if (!len)
            continue;
        int r = parse_graph6(line);
        if (r == -1) {
            fprintf(stderr, "malformed graph6: %s\n", line);
            return 1;
        }
        if (r == -2) {
            fprintf(stderr, "graph too large: %s\n", line);
            return 1;
        }
        if (!strcmp(mode, "elt"))
            do_elt(line);
        else if (!strcmp(mode, "dc"))
            do_dc(line);
        else {
            fprintf(stderr, "unknown mode: %s\n", mode);
            return 1;
        }
        graph_index++;
    }
    write_summary();
    if (summary_fp != stderr)
        fclose(summary_fp);
    /* non-zero exit when an ELT pair had no witness */
    for (int nn = 2; nn <= MAXN; nn++)
        for (int k = 1; k <= nn; k++)
            if (agg[nn][k].failed)
                return 2;
    return 0;
}
