/* tfg.c -- exhaustive enumeration of triangle-free graphs up to isomorphism
 * (n <= 11), exact MaxCut, and the full bipartization table.
 *
 * Build: gcc -O2 -o tfg tfg.c
 * Run:   ./tfg 10 > n10_table.txt
 *
 * Exhaustive by construction: every triangle-free graph on k+1 vertices is
 * obtained from one on k vertices by deleting a vertex; that vertex has an
 * independent neighbourhood, and every independent set of every level-k
 * representative is tried.
 *
 * Canonical form: equitable refinement (by degree, then neighbour-count
 * splitting) followed by exhaustive minimisation of the adjacency bit string
 * over all orderings that respect the cells.  The key is an actual adjacency
 * matrix, so equal keys <=> isomorphic graphs.
 */
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#define MAXN 11

typedef struct { uint8_t n; uint16_t adj[MAXN]; } Graph;

/* ------------------------- canonical form ------------------------- */
static int cn;
static uint16_t cA[MAXN];
static int ncell, cellSize[MAXN], cellList[MAXN][MAXN];
static int bestOrd[MAXN], curOrd[MAXN], used[MAXN];
static uint64_t bestKey;
static int totalBits;

static void refine(void) {
    int done[MAXN];
    memset(done, 0, sizeof done);
    ncell = 0;
    for (int d = 0; d <= cn; d++) {
        int tmp[MAXN], sz = 0;
        for (int v = 0; v < cn; v++)
            if (!done[v] && __builtin_popcount(cA[v]) == d) tmp[sz++] = v;
        if (sz) {
            for (int t = 0; t < sz; t++) { cellList[ncell][t] = tmp[t]; done[tmp[t]] = 1; }
            cellSize[ncell++] = sz;
        }
    }
    int changed = 1;
    while (changed) {
        changed = 0;
        for (int c = 0; c < ncell && !changed; c++) {
            uint16_t cmask = 0;
            for (int t = 0; t < cellSize[c]; t++) cmask |= (uint16_t)(1u << cellList[c][t]);
            int cnt[MAXN];
            for (int t = 0; t < cellSize[c]; t++)
                cnt[t] = __builtin_popcount(cA[cellList[c][t]] & cmask);
            int all = 1;
            for (int t = 1; t < cellSize[c]; t++) if (cnt[t] != cnt[0]) { all = 0; break; }
            if (all) continue;
            int vals[MAXN], ng = 0;
            for (int t = 0; t < cellSize[c]; t++) {
                int f = 0;
                for (int u = 0; u < ng; u++) if (vals[u] == cnt[t]) f = 1;
                if (!f) vals[ng++] = cnt[t];
            }
            for (int a = 0; a < ng; a++)
                for (int b = a + 1; b < ng; b++)
                    if (vals[b] < vals[a]) { int z = vals[a]; vals[a] = vals[b]; vals[b] = z; }
            int newlists[MAXN][MAXN], newsz[MAXN];
            for (int g = 0; g < ng; g++) {
                newsz[g] = 0;
                for (int t = 0; t < cellSize[c]; t++)
                    if (cnt[t] == vals[g]) newlists[g][newsz[g]++] = cellList[c][t];
            }
            int extra = ng - 1;
            for (int cc = ncell - 1; cc > c; cc--) {
                cellSize[cc + extra] = cellSize[cc];
                for (int t = 0; t < cellSize[cc]; t++) cellList[cc + extra][t] = cellList[cc][t];
            }
            for (int g = 0; g < ng; g++) {
                cellSize[c + g] = newsz[g];
                for (int t = 0; t < newsz[g]; t++) cellList[c + g][t] = newlists[g][t];
            }
            ncell += extra;
            changed = 1;
        }
    }
}

static uint64_t keyOfOrder(const int *o) {
    uint64_t k = 0;
    for (int p = 1; p < cn; p++)
        for (int i = 0; i < p; i++)
            if ((cA[o[i]] >> o[p]) & 1)
                k |= 1ULL << (totalBits - 1 - (p * (p - 1) / 2 + i));
    return k;
}

static void rec(int p, uint64_t key, int alreadyLess) {
    if (p == cn) {
        if (key < bestKey) {
            bestKey = key;
            memcpy(bestOrd, curOrd, sizeof(int) * (size_t)cn);
        }
        return;
    }
    int cid = 0, acc = 0;
    while (p >= acc + cellSize[cid]) { acc += cellSize[cid]; cid++; }
    int base = p * (p - 1) / 2;
    uint64_t mask = ((1ULL << (p * (p + 1) / 2)) - 1) << (totalBits - p * (p + 1) / 2);
    for (int t = 0; t < cellSize[cid]; t++) {
        int v = cellList[cid][t];
        if (used[v]) continue;
        uint64_t add = 0;
        for (int i = 0; i < p; i++)
            if ((cA[curOrd[i]] >> v) & 1) add |= 1ULL << (totalBits - 1 - base - i);
        uint64_t nk = key | add;
        int nl = alreadyLess;
        if (!alreadyLess) {
            uint64_t np = nk & mask, bp = bestKey & mask;
            if (np > bp) continue;
            if (np < bp) nl = 1;
        }
        used[v] = 1;
        curOrd[p] = v;
        rec(p + 1, nk, nl);
        used[v] = 0;
    }
}

static uint64_t canonical(const Graph *g) {
    cn = g->n;
    totalBits = cn * (cn - 1) / 2;
    for (int i = 0; i < cn; i++) cA[i] = g->adj[i];
    refine();
    memset(used, 0, sizeof used);
    int p = 0;
    for (int c = 0; c < ncell; c++)
        for (int t = 0; t < cellSize[c]; t++) curOrd[p++] = cellList[c][t];
    bestKey = keyOfOrder(curOrd);
    memcpy(bestOrd, curOrd, sizeof(int) * (size_t)cn);
    rec(0, 0, 0);
    return bestKey;
}

/* ------------------------- key hash set ------------------------- */
#define HASHBITS 20
#define HASHSIZE (1u << HASHBITS)
static uint64_t hkeys[HASHSIZE];

static void hclear(void) { memset(hkeys, 0xff, sizeof hkeys); }

static int hinsert(uint64_t k) {
    uint32_t h = (uint32_t)((k * 11400714819323198485ULL) >> (64 - HASHBITS));
    while (hkeys[h] != ~0ULL) {
        if (hkeys[h] == k) return 0;
        h = (h + 1) & (HASHSIZE - 1);
    }
    hkeys[h] = k;
    return 1;
}

/* ------------------------- exact MaxCut ------------------------- */
/* Every cut can be complemented, so vertex 0 is fixed on one side:
 * 2^(n-1) cuts are evaluated. */
static int maxcut(const Graph *g) {
    int n = g->n, best = -1;
    uint32_t lim = 1u << (n - 1);
    for (uint32_t mask = 0; mask < lim; mask++) {
        uint32_t S = 1u | (mask << 1);
        int cut = 0;
        for (int i = 0; i < n; i++)
            if ((S >> i) & 1)
                cut += __builtin_popcount((unsigned)(g->adj[i] & (uint16_t)~S));
        if (cut > best) best = cut;
    }
    return best;
}

/* ------------------------- main ------------------------- */
static Graph *A, *B;
static size_t nA, nB, capA, capB;

int main(int argc, char **argv) {
    int N = argc > 1 ? atoi(argv[1]) : 10;
    if (N < 1 || N > MAXN) { fprintf(stderr, "usage: %s N (1..%d)\n", argv[0], MAXN); return 1; }
    capA = 1024; A = malloc(capA * sizeof(Graph));
    nA = 1; A[0].n = 1; A[0].adj[0] = 0;
    printf("C 1 1\n");
    for (int k = 1; k < N; k++) {
        hclear(); nB = 0;
        for (size_t gi = 0; gi < nA; gi++) {
            const Graph *g = &A[gi];
            int lim = 1 << k;
            for (int S = 0; S < lim; S++) {
                int ok = 1, t = S;
                while (t) {
                    int v = __builtin_ctz(t); t &= t - 1;
                    if (g->adj[v] & S) { ok = 0; break; }
                }
                if (!ok) continue;
                Graph h = *g;
                h.n = (uint8_t)(k + 1);
                h.adj[k] = (uint16_t)S;
                t = S;
                while (t) { int v = __builtin_ctz(t); t &= t - 1; h.adj[v] |= (uint16_t)(1u << k); }
                uint64_t key = canonical(&h);
                if (hinsert(key)) {
                    if (nB == capB) { capB = capB ? capB * 2 : 1024; B = realloc(B, capB * sizeof(Graph)); }
                    B[nB++] = h;
                }
            }
        }
        Graph *tg = A; A = B; B = tg;
        size_t tn = nA; nA = nB; nB = tn;
        size_t tc = capA; capA = capB; capB = tc;
        printf("C %d %zu\n", k + 1, nA);
        fflush(stdout);
    }
    int maxb = -1, hist[64];
    memset(hist, 0, sizeof hist);
    size_t narg = 0;
    size_t *arg = malloc(nA * sizeof(size_t));
    for (size_t gi = 0; gi < nA; gi++) {
        const Graph *g = &A[gi];
        int m = 0;
        for (int i = 0; i < g->n; i++) m += __builtin_popcount(g->adj[i]);
        m /= 2;
        int b = m - maxcut(g);
        if (b < 64) hist[b]++;
        if (b > maxb) { maxb = b; narg = 0; arg[narg++] = gi; }
        else if (b == maxb) arg[narg++] = gi;
    }
    printf("S level %d graphs %zu maxbip %d\n", N, nA, maxb);
    printf("H");
    for (int b = 0; b <= maxb; b++) printf(" %d:%d", b, hist[b]);
    printf("\nE");
    for (size_t i = 0; i < narg; i++) printf(" %zu", arg[i]);
    printf("\n");
    for (size_t gi = 0; gi < nA; gi++) {
        const Graph *g = &A[gi];
        int m = 0;
        for (int i = 0; i < g->n; i++) m += __builtin_popcount(g->adj[i]);
        m /= 2;
        int mc = maxcut(g);
        printf("G %zu %d %d %d %d %llx :", gi, g->n, m, mc, m - mc,
               (unsigned long long)canonical(g));
        for (int i = 0; i < g->n; i++)
            for (int j = i + 1; j < g->n; j++)
                if ((g->adj[i] >> j) & 1) printf(" %d-%d", i, j);
        printf("\n");
    }
    free(arg);
    return 0;
}
