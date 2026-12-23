/*
 * deepsearch.c -- hereditary (tau-deep) exhaustive search for a
 * counterexample to tau(G) <= n - H(n) (Erdos #151).
 *
 * Theory
 * ------
 * Let H = H(n) := max{k : R(3,k) <= n} for the target order n, and let G be
 * an n-vertex counterexample, tau(G) >= n - H + 1.  For every induced
 * subgraph S of G on m vertices:
 *      tau(G) <= tau(S) + (n - m)      (hit S, then all vertices outside S)
 * so   tau(S) >= m - H + 1.
 * Every induced subgraph of a counterexample therefore satisfies the
 * hereditary condition
 *      tau(S) >= |S| - H + 1                                (D)
 * and (D) is hereditary by the same inequality applied inside S.  So if no
 * m-vertex graph satisfies (D) for every induced subgraph, there is no
 * counterexample on n vertices.
 *
 * Algorithm
 * ---------
 * Orderly generation one vertex at a time: level m holds one representative
 * of every isomorphism class of m-vertex graphs all of whose induced
 * subgraphs satisfy (D), kept in nauty's canonical form.  Each survivor is
 * extended by a new vertex with every possible neighbourhood
 * N subset of {0,...,m-1}; the extension is kept iff it satisfies (D).
 * tau is decided exactly by tau.c.
 *
 * Usage: deepsearch H maxlevel [dumpfile]
 * Prints per-level counts.  If dumpfile is given, level maxlevel survivors
 * are written there in graph6 (they are the only possible counterexamples).
 */
#include "tau.h"
#include <nauty/nauty.h>
#include <omp.h>

#define DS_MAXN 32

/* ------------------------------------------------------------------ */
/* canonical form with nauty                                          */
/* ------------------------------------------------------------------ */

static void canon_form(const uint64_t *rows, int m, uint64_t *out)
{
    static _Thread_local graph g[DS_MAXN], cg[DS_MAXN], workspace[100 * DS_MAXN];
    int lab[DS_MAXN], ptn[DS_MAXN], orbits[DS_MAXN];

    statsblk stats;
    memset(g, 0, sizeof g);
    for (int i = 0; i < m; i++)
        for (int j = 0; j < m; j++)
            if ((rows[i] >> j) & 1) ADDELEMENT1(GRAPHROW1(g, i, 1), j);
    for (int i = 0; i < m; i++) lab[i] = i;
    DEFAULTOPTIONS_GRAPH(options);
    options.getcanon = TRUE;
    options.defaultptn = TRUE;
    nauty(g, lab, ptn, NULL, orbits, &options, &stats, workspace,
          (int)(sizeof workspace / sizeof(workspace[0])), 1, m, cg);
    memset(out, 0, (size_t)m * sizeof(uint64_t));
    for (int i = 0; i < m; i++)
        for (int j = 0; j < m; j++)
            if (ISELEMENT1(GRAPHROW1(cg, i, 1), j)) out[i] |= 1ULL << j;
}

/* ------------------------------------------------------------------ */
/* per-level storage with hash deduplication                           */
/* ------------------------------------------------------------------ */

typedef struct {
    int m;              /* vertices per graph      */
    long count, cap;    /* graphs                  */
    uint64_t *data;     /* count * m words         */
    long hsize, hfill;
    uint64_t *hkey;
    long *hidx;
} Level;

static uint64_t hash_rows(const uint64_t *rows, int m)
{
    uint64_t h = 1469598103934665603ULL;
    for (int i = 0; i < m; i++) {
        h ^= rows[i];
        h *= 1099511628211ULL;
        h ^= h >> 29;
    }
    return h;
}

static void level_init(Level *L, int m)
{
    memset(L, 0, sizeof *L);
    L->m = m;
    L->hsize = 1 << 12;
    L->hkey = malloc((size_t)L->hsize * sizeof(uint64_t));
    L->hidx = malloc((size_t)L->hsize * sizeof(long));
    for (long i = 0; i < L->hsize; i++) L->hidx[i] = -1;
}

static void level_free(Level *L)
{
    free(L->data);
    free(L->hkey);
    free(L->hidx);
    memset(L, 0, sizeof *L);
}

static int level_insert(Level *L, const uint64_t *rows)
{
    if ((L->hfill + 1) * 4 >= L->hsize * 3) {   /* rehash at 3/4 load */
        long os = L->hsize;
        uint64_t *ok = L->hkey;
        long *oi = L->hidx;
        L->hsize *= 2;
        L->hkey = malloc((size_t)L->hsize * sizeof(uint64_t));
        L->hidx = malloc((size_t)L->hsize * sizeof(long));
        for (long i = 0; i < L->hsize; i++) L->hidx[i] = -1;
        L->hfill = 0;
        for (long s = 0; s < os; s++)
            if (oi[s] >= 0) {
                uint64_t key = ok[s];
                long pos = (long)(key & (uint64_t)(L->hsize - 1));
                while (L->hidx[pos] >= 0) pos = (pos + 1) & (L->hsize - 1);
                L->hkey[pos] = key;
                L->hidx[pos] = oi[s];
                L->hfill++;
            }
        free(ok);
        free(oi);
    }
    uint64_t key = hash_rows(rows, L->m);
    long pos = (long)(key & (uint64_t)(L->hsize - 1));
    while (L->hidx[pos] >= 0) {
        if (L->hkey[pos] == key) {
            const uint64_t *o = L->data + L->hidx[pos] * L->m;
            int same = 1;
            for (int i = 0; i < L->m && same; i++) same = (o[i] == rows[i]);
            if (same) return 0;
        }
        pos = (pos + 1) & (L->hsize - 1);
    }
    if (L->count == L->cap) {
        L->cap = L->cap ? 2 * L->cap : 1024;
        L->data = realloc(L->data, (size_t)L->cap * L->m * sizeof(uint64_t));
    }
    memcpy(L->data + L->count * L->m, rows, (size_t)L->m * sizeof(uint64_t));
    L->hkey[pos] = key;
    L->hidx[pos] = L->count;
    L->hfill++;
    L->count++;
    return 1;
}

/* ------------------------------------------------------------------ */
/* extension test                                                     */
/* ------------------------------------------------------------------ */

static int H_target;

/* does the (m+1)-vertex graph S' satisfy (D)?  S has m vertices. */
static int ok_extension(const uint64_t *rows, int m1)
{
    Graph g;
    g.n = m1;
    for (int i = 0; i < m1; i++) g.adj[i] = rows[i];
    /* (D): tau(S') >= m1 - H + 1, i.e. not tau <= m1 - H */
    if (m1 - H_target < 0) return 1;
    if (alpha_exact(&g) >= H_target) return 0;          /* cheap necessary test */
    if (omega_exact(&g) > H_target) return 0;           /* cheap necessary test */
    if (tau_le(&g, m1 - H_target)) return 0;
    return 1;
}

int main(int argc, char **argv)
{
    if (argc < 3) {
        fprintf(stderr, "usage: deepsearch H maxlevel [dumpfile]\n");
        return 1;
    }
    H_target = atoi(argv[1]);
    int maxlevel = atoi(argv[2]);
    const char *dump = argc > 3 ? argv[3] : NULL;

    Level cur, nxt;
    level_init(&cur, 0);
    uint64_t empty = 0;
    level_insert(&cur, &empty);

    for (int m = 0; m < maxlevel; m++) {
        level_init(&nxt, m + 1);
        double t0 = omp_get_wtime();
#pragma omp parallel
        {
            Level local;
            level_init(&local, m + 1);
#pragma omp for schedule(dynamic, 4)
            for (long s = 0; s < cur.count; s++) {
                const uint64_t *S = cur.data + s * cur.m;
                uint64_t ext[DS_MAXN];
                for (int i = 0; i < m; i++) ext[i] = S[i];
                ext[m] = 0;
                for (uint64_t N = 0; N < (1ULL << m); N++) {
                    ext[m] = N;
                    for (int i = 0; i < m; i++)
                        if ((N >> i) & 1) ext[i] |= 1ULL << m;
                    if (ok_extension(ext, m + 1)) {
                        uint64_t can[DS_MAXN];
                        canon_form(ext, m + 1, can);
                        level_insert(&local, can);
                    }
                    for (int i = 0; i < m; i++)
                        if ((N >> i) & 1) ext[i] &= ~(1ULL << m);
                }
            }
#pragma omp critical
            {
                for (long s = 0; s < local.count; s++)
                    level_insert(&nxt, local.data + s * local.m);
            }
            level_free(&local);
        }
        printf("level %d: %ld graphs  (%.1fs)\n", m + 1, nxt.count, omp_get_wtime() - t0);
        fflush(stdout);
        level_free(&cur);
        cur = nxt;
    }

    if (dump && cur.count) {
        FILE *f = fopen(dump, "w");
        char s[512];
        for (long i = 0; i < cur.count; i++) {
            Graph g;
            g.n = cur.m;
            for (int j = 0; j < cur.m; j++) g.adj[j] = cur.data[i * cur.m + j];
            g6_print(&g, s);
            fprintf(f, "%s\n", s);
        }
        fclose(f);
    }
    level_free(&cur);
    return 0;
}
