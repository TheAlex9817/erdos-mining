/* exact_dfs.c
 *
 * Exhaustive search for R(m): the largest N such that there is a set
 * A subset {0,...,N} of size at most m with {0,...,N} subset A+A.
 * Here m counts all elements of A INCLUDING 0.
 *
 * Relation to OEIS:
 *   R(m) = A001212(m-1) for m>=2, R(1)=0.
 *   g(n) = min{m : R(m) >= n}, g(0)=1.
 *
 * Algorithm: complete backtracking.  At a state S (chosen elements) with
 * r = m - |S| elements left, choose an uncovered sum s in [0,N] that has
 * the fewest feasible representations s = a+b with a<=b and #missing
 * elements <= r.  Branch on adding the missing elements of such a pair.
 * Prune when (#uncovered sums > |S|*r + r*(r+1)/2).  Memoize failed
 * selected masks (the sumset is a function of the mask alone).
 *
 * Usage: exact_dfs m N [--node-limit L] [--witness]
 * Prints FEASIBLE / INFEASIBLE / LIMIT and node count, and a witness.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>

#define MAXN 260
#define WORDS ((MAXN + 63) / 64)

typedef struct {
    uint64_t w[WORDS];
} bits;

static inline int bit_get(const bits *b, int i) { return (b->w[i >> 6] >> (i & 63)) & 1u; }
static inline void bit_set(bits *b, int i) { b->w[i >> 6] |= (1ULL << (i & 63)); }
static inline int bit_count_diff(const bits *a, const bits *b, int nbits) {
    int c = 0;
    int nw = (nbits + 63) / 64;
    for (int i = 0; i < nw; i++) {
        uint64_t d = a->w[i] & ~b->w[i];
        c += __builtin_popcountll(d);
    }
    return c;
}

static int M, N;
static int NX, NY;        /* element mask uses X words (NX elements), coverage uses Y */
static int XWORDS, YWORDS;
static long long nodes, node_limit;
static int found;
static int bestA[300];

/* hash table for failed masks */
typedef struct {
    uint64_t *keys;       /* NX*XWORDS each, 0 = empty slot (mask nonzero always) */
    uint32_t *used;
    size_t cap, count;
} hashmem;

static hashmem HM;

static size_t hash_mask(const uint64_t *k) {
    uint64_t h = 1469598103934665603ULL;
    for (int i = 0; i < XWORDS; i++) {
        h ^= k[i];
        h *= 1099511628211ULL;
        h ^= h >> 29;
    }
    return (size_t)h;
}
static int hm_has(const uint64_t *k) {
    if (HM.cap == 0) return 0;
    size_t mask = HM.cap - 1;
    size_t pos = hash_mask(k) & mask;
    while (HM.used[pos]) {
        if (memcmp(&HM.keys[pos*XWORDS], k, XWORDS*sizeof(uint64_t)) == 0) return 1;
        pos = (pos + 1) & mask;
    }
    return 0;
}
static void hm_grow(void);
static void hm_add(const uint64_t *k) {
    if ((HM.count + 1) * 10 >= HM.cap * 7) hm_grow();
    size_t mask = HM.cap - 1;
    size_t pos = hash_mask(k) & mask;
    while (HM.used[pos]) {
        if (memcmp(&HM.keys[pos*XWORDS], k, XWORDS*sizeof(uint64_t)) == 0) return;
        pos = (pos + 1) & mask;
    }
    HM.used[pos] = 1;
    memcpy(&HM.keys[pos*XWORDS], k, XWORDS*sizeof(uint64_t));
    HM.count++;
}
#define HM_MAX_CAP (1u << 22)
static void hm_grow(void) {
    size_t oldcap = HM.cap;
    if (oldcap >= HM_MAX_CAP) {
        /* bounded memory: clear table */
        memset(HM.used, 0, oldcap * sizeof(uint32_t));
        HM.count = 0;
        return;
    }
    uint64_t *oldk = HM.keys;
    uint32_t *oldu = HM.used;
    HM.cap = oldcap ? oldcap * 2 : (1u << 20);
    if (HM.cap > HM_MAX_CAP) HM.cap = HM_MAX_CAP;
    HM.keys = calloc(HM.cap * XWORDS, sizeof(uint64_t));
    HM.used = calloc(HM.cap, sizeof(uint32_t));
    HM.count = 0;
    if (!HM.keys || !HM.used) { fprintf(stderr, "oom\n"); exit(2); }
    if (oldk) {
        for (size_t i = 0; i < oldcap; i++) if (oldu[i]) hm_add(&oldk[i*XWORDS]);
        free(oldk); free(oldu);
    }
}
static void hm_free(void) { free(HM.keys); free(HM.used); }

/* precomputed pairs for each sum s */
typedef struct { int a, b; } pair_t;
static pair_t *pairs[MAXN+1];
static int npairs[MAXN+1];

/* recursive */
static int dfs(bits *sel, bits *cov) {
    nodes++;
    if (node_limit && nodes > node_limit) { node_limit = -1; return -2; }
    int c = 0;
    for (int i = 0; i < XWORDS; i++) c += __builtin_popcountll(sel->w[i]);
    /* check full coverage 0..N */
    int U = 0;
    for (int s = 0; s <= N; s++) if (!bit_get(cov, s)) U++;
    if (U == 0) {
        int nsel = 0;
        for (int e = 0; e <= N; e++) if (bit_get(sel, e)) bestA[nsel++] = e;
        bestA[nsel] = -1;
        found = nsel;
        return 1;
    }
    int r = M - c;
    if (r <= 0) {
        /* fail */
        hm_add(sel->w);
        return 0;
    }
    if (U > c * r + r * (r + 1) / 2) {
        hm_add(sel->w);
        return 0;
    }
    if (hm_has(sel->w)) return 0;
    /* choose uncovered s minimizing feasible pairs count; tie prefer larger s? try smallest first */
    int best_s = -1, best_cnt = 1 << 30;
    for (int s = 1; s <= N; s++) {
        if (bit_get(cov, s)) continue;
        int cnt = 0;
        for (int p = 0; p < npairs[s]; p++) {
            int a = pairs[s][p].a, b = pairs[s][p].b;
            int miss = (bit_get(sel, a) ? 0 : 1) + ((b != a && !bit_get(sel, b)) ? 1 : 0);
            if (miss <= r) cnt++;
        }
        if (cnt == 0) { hm_add(sel->w); return 0; }
        if (cnt < best_cnt) { best_cnt = cnt; best_s = s; if (cnt == 1) break; }
    }
    /* collect child masks from pairs of best_s */
    uint64_t children[512][WORDS];
    int nchild = 0;
    for (int p = 0; p < npairs[best_s]; p++) {
        int a = pairs[best_s][p].a, b = pairs[best_s][p].b;
        int miss = (bit_get(sel, a) ? 0 : 1) + ((b != a && !bit_get(sel, b)) ? 1 : 0);
        if (miss == 0) continue; /* would mean covered */
        if (miss > r) continue;
        uint64_t child[WORDS];
        memcpy(child, sel->w, XWORDS * sizeof(uint64_t));
        if (a < NX) child[a >> 6] |= 1ULL << (a & 63);
        if (b < NX) child[b >> 6] |= 1ULL << (b & 63);
        /* dedupe */
        int dup = 0;
        for (int q = 0; q < nchild; q++) {
            if (memcmp(children[q], child, XWORDS * sizeof(uint64_t)) == 0) { dup = 1; break; }
        }
        if (dup) continue;
        if (nchild < 512) { memcpy(children[nchild], child, XWORDS * sizeof(uint64_t)); nchild++; }
    }
    /* branch ordering: try fewer missing first (miss ascending) */
    /* simple insertion sort by popcount of new elements */
    int order[512];
    int pc[512];
    for (int q = 0; q < nchild; q++) {
        int cc = 0;
        for (int i = 0; i < XWORDS; i++) cc += __builtin_popcountll(children[q][i]);
        pc[q] = cc; order[q] = q;
    }
    for (int i = 1; i < nchild; i++) {
        int oi = order[i], key = pc[oi], j = i - 1;
        while (j >= 0 && pc[order[j]] > key) { order[j+1] = order[j]; j--; }
        order[j+1] = oi;
    }
    for (int oi = 0; oi < nchild; oi++) {
        int q = order[oi];
        bits nsel; memcpy(&nsel, children[q], sizeof(bits));
        /* compute new coverage from nsel: can update from sel by only new sums, but recompute simple */
        bits ncov = *cov;
        /* find newly added elements: bits in nsel not in sel */
        for (int e = 0; e < NX; e++) {
            if (bit_get(&nsel, e) && !bit_get(sel, e)) {
                /* add e + f for all f in nsel (including e) */
                for (int f = 0; f <= N; f++) {
                    if (bit_get(&nsel, f)) {
                        int s = e + f;
                        if (s <= N) bit_set(&ncov, s);
                    }
                }
            }
        }
        int res = dfs(&nsel, &ncov);
        if (res == 1) return 1;
        if (res == -2) return -2;
    }
    hm_add(sel->w);
    return 0;
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: %s m N [--node-limit L]\n", argv[0]); return 1; }
    M = atoi(argv[1]); N = atoi(argv[2]);
    node_limit = 0;
    for (int i = 3; i < argc; i++) {
        if (!strcmp(argv[i], "--node-limit") && i+1 < argc) node_limit = atoll(argv[++i]);
    }
    NX = N + 1; if (NX > MAXN) NX = MAXN;
    XWORDS = (NX + 63) / 64;
    YWORDS = (N + 64) / 64;
    for (int s = 1; s <= N; s++) {
        int cnt = 0;
        for (int a = 0; a <= s/2; a++) {
            int b = s - a;
            if (b <= N) cnt++;
        }
        pairs[s] = malloc(sizeof(pair_t) * (cnt > 0 ? cnt : 1));
        npairs[s] = 0;
        for (int a = 0; a <= s/2; a++) {
            int b = s - a;
            if (b <= N) pairs[s][npairs[s]++] = (pair_t){a, b};
        }
    }
    HM.cap = 0; HM.used = NULL; HM.keys = NULL; HM.count = 0;
    bits sel = {{0}}, cov = {{0}};
    /* For n>=1, basis must contain 0 and 1; include them initially to cut branching */
    if (N >= 1) {
        bit_set(&sel, 0); bit_set(&sel, 1);
        bit_set(&cov, 0); bit_set(&cov, 1); bit_set(&cov, 2);
        if (N < 2) { /* handled */ }
    } else {
        bit_set(&sel, 0); bit_set(&cov, 0);
    }
    nodes = 0;
    int res = dfs(&sel, &cov);
    const char *st = res == 1 ? "FEASIBLE" : res == 0 ? "INFEASIBLE" : "LIMIT";
    printf("m=%d N=%d status=%s nodes=%lld\n", M, N, st, nodes);
    if (res == 1) {
        printf("witness_size=%d witness=", found);
        for (int i = 0; bestA[i] >= 0; i++) printf("%d%s", bestA[i], bestA[i+1] >= 0 ? "," : "\n");
    }
    hm_free();
    return res == 1 ? 0 : (res == 0 ? 10 : 20);
}
