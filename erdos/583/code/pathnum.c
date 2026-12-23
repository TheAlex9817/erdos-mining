/* pathnum.c -- exact minimum path-partition number of a small graph.
 *
 * Problem: partition E(G) into the fewest simple paths (edge-disjoint,
 * covering every edge).  This number is written mu(G) below.
 *
 * Method: iterative deepening over the number k of paths, with an exact
 * branch-and-bound search.  A state is a mask U of uncovered edges and a
 * budget r of paths still allowed.  We branch on the lowest edge e of U:
 * every simple path P contained in U and containing e is enumerated exactly
 * once (a u-side path A attached at u, a v-side path B attached at v,
 * P = reverse(A) + e + B), and we recurse on (U \ P, r-1).  This is a
 * complete search: any partition of U into r paths has exactly one path P
 * containing e, and P appears in the enumeration.
 *
 * Pruning:
 *   - per component lower bound: a component with v_c vertices, m_c edges
 *     and o_c odd-degree vertices needs at least max(1, o_c/2,
 *     ceil(m_c/(v_c-1))) paths (a path in it has at most v_c-1 edges);
 *   - failed states are memoised (exact keys, no collisions);
 *   - r == 1 is decided directly (U must be a simple path).
 *
 * Input: graph6 lines.  Output: graph6, mu, search nodes, and one optimal
 * decomposition as paths "a-b-c" separated by ';' (vertices 0-based).
 *
 * Build: gcc -O3 -march=native -o pathnum pathnum.c
 */
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#define MAXN 12
#define MAXM 66

static int n, m;
static int eu[MAXM], ev[MAXM];
static int inc[MAXN][MAXM];
static int incd[MAXN];
static uint64_t fullmask;

static uint64_t sol[MAXM];
static int sol_depth;

static uint64_t *memo;
static uint64_t memo_cap, memo_cnt, memo_limit;
static uint64_t nodes;
static uint64_t node_limit;

static uint64_t mix64(uint64_t x) {
    x += 0x9e3779b97f4a7c15ULL;
    x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL;
    x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL;
    return x ^ (x >> 31);
}

static int memo_get(uint64_t key) {
    uint64_t h = mix64(key) & (memo_cap - 1);
    while (memo[h]) {
        if (memo[h] == key) return 1;
        h = (h + 1) & (memo_cap - 1);
    }
    return 0;
}

static void memo_put(uint64_t key) {
    if (memo_cnt >= memo_limit) {
        memset(memo, 0, memo_cap * sizeof(uint64_t));
        memo_cnt = 0;
    }
    uint64_t h = mix64(key) & (memo_cap - 1);
    while (memo[h]) {
        if (memo[h] == key) return;
        h = (h + 1) & (memo_cap - 1);
    }
    memo[h] = key;
    memo_cnt++;
}

static int par[MAXN];
static int find(int x) { while (par[x] != x) { par[x] = par[par[x]]; x = par[x]; } return x; }

static int lower_bound_mask(uint64_t U) {
    int dg[MAXN];
    int vc[MAXN], mc[MAXN], oc[MAXN];
    memset(dg, 0, sizeof dg);
    memset(vc, 0, sizeof vc);
    memset(mc, 0, sizeof mc);
    memset(oc, 0, sizeof oc);
    for (int i = 0; i < n; i++) par[i] = i;
    uint64_t W = U;
    while (W) {
        int e = __builtin_ctzll(W);
        W &= W - 1;
        int u = eu[e], v = ev[e];
        dg[u]++; dg[v]++;
        int a = find(u), b = find(v);
        if (a != b) par[a] = b;
    }
    for (int v = 0; v < n; v++)
        if (dg[v] > 0) {
            vc[find(v)]++;
            if (dg[v] & 1) oc[find(v)]++;
        }
    W = U;
    while (W) {
        int e = __builtin_ctzll(W);
        W &= W - 1;
        mc[find(eu[e])]++;
    }
    int lb = 0;
    for (int v = 0; v < n; v++) {
        if (mc[v] == 0) continue;
        int c = oc[v] / 2;
        if (c < 1) c = 1;
        int bylen = (mc[v] + vc[v] - 2) / (vc[v] - 1);
        if (bylen > c) c = bylen;
        lb += c;
    }
    return lb;
}

/* U (nonempty mask of edges) is exactly one simple path? */
static int is_simple_path(uint64_t U) {
    int dg[MAXN];
    memset(dg, 0, sizeof dg);
    int start = -1;
    uint64_t W = U;
    while (W) {
        int e = __builtin_ctzll(W);
        W &= W - 1;
        dg[eu[e]]++; dg[ev[e]]++;
        start = eu[e];
    }
    int ends = 0, bad = 0, seen = 0;
    for (int v = 0; v < n; v++) {
        if (dg[v] == 1) ends++;
        else if (dg[v] > 2) bad = 1;
        if (dg[v] > 0) seen++;
    }
    if (bad || ends != 2) return 0;
    /* connectivity check over vertices with degree > 0 */
    for (int i = 0; i < n; i++) par[i] = i;
    W = U;
    while (W) {
        int e = __builtin_ctzll(W);
        W &= W - 1;
        int a = find(eu[e]), b = find(ev[e]);
        if (a != b) par[a] = b;
    }
    int root = find(start);
    for (int v = 0; v < n; v++)
        if (dg[v] > 0 && find(v) != root) return 0;
    return 1;
}

static int search(uint64_t U, int r, int depth);

/* B-side enumeration: simple paths starting at b, all inside U, using
 * edgesB so far, visiting visB. For every such path B (possibly empty),
 * the full path is edgesA + {e} + B and we recurse. */
static int enumB(uint64_t U, int r, int depth, int e, uint64_t edgesA, uint64_t visA,
                 uint64_t edgesB, uint64_t visB, int b) {
    uint64_t P = edgesA | (1ULL << e) | edgesB;
    if (search(U & ~P, r - 1, depth + 1)) {
        sol[depth] = P;
        return 1;
    }
    for (int i = 0; i < incd[b]; i++) {
        int f = inc[b][i];
        if (!((U >> f) & 1)) continue;
        if ((edgesA >> f) & 1) continue;
        if ((edgesB >> f) & 1) continue;
        int w = eu[f] == b ? ev[f] : eu[f];
        if ((visA >> w) & 1) continue;
        if ((visB >> w) & 1) continue;
        if (enumB(U, r, depth, e, edgesA, visA, edgesB | (1ULL << f), visB | (1ULL << w), w)) return 1;
    }
    return 0;
}

/* A-side enumeration: simple paths starting at a, inside U, avoiding visA
 * except a itself. For each A, run the B enumeration. */
static int enumA(uint64_t U, int r, int depth, int e, int v, uint64_t edgesA, uint64_t visA, int a) {
    if (enumB(U, r, depth, e, edgesA, visA, 0, 1ULL << v, v)) return 1;
    for (int i = 0; i < incd[a]; i++) {
        int f = inc[a][i];
        if (!((U >> f) & 1)) continue;
        if ((edgesA >> f) & 1) continue;
        int w = eu[f] == a ? ev[f] : eu[f];
        if ((visA >> w) & 1) continue;
        if (w == v) continue;
        if (enumA(U, r, depth, e, v, edgesA | (1ULL << f), visA | (1ULL << w), w)) return 1;
    }
    return 0;
}

static int search(uint64_t U, int r, int depth) {
    if (U == 0) { sol_depth = depth; return 1; }
    if (r == 0) return 0;
    if (lower_bound_mask(U) > r) return 0;
    /* Key packs (U, r).  r <= n-1 <= 9 for n <= 11 (Lovasz: floor(n/2)
     * paths and cycles, hence at most n-1 paths), so 5 bits suffice and
     * (U << 5) | r is injective for U < 2^59. */
    uint64_t key = (U << 5) | (uint64_t)r;
    if (memo_get(key)) return 0;
    if (node_limit && nodes >= node_limit) return 0; /* abort: reported as UNK */
    nodes++;
    if (r == 1) {
        if (is_simple_path(U)) { sol[depth] = U; sol_depth = depth + 1; return 1; }
        memo_put(key);
        return 0;
    }
    int e = __builtin_ctzll(U);
    int u = eu[e], v = ev[e];
    if (enumA(U, r, depth, e, v, 0, 1ULL << u, u)) return 1;
    memo_put(key);
    return 0;
}

/* ---------- graph6 ---------- */

static int read_graph6(const char *s) {
    const unsigned char *p = (const unsigned char *)s;
    if (*p == '>') { /* header */ while (*p && *p != '\n') p++; }
    if (!*p) return 0;
    int nn;
    if (p[0] == '~') return -1; /* extended format unsupported (n > 62) */
    nn = p[0] - 63; p++;
    if (nn < 1 || nn > MAXN || nn > 62) return -1;
    n = nn;
    static unsigned char bits[4096];
    int idx = 0;
    /* decode remaining chars into bit stream */
    while (*p && *p != '\n' && *p != '\r') {
        int val = *p - 63;
        if (val < 0 || val > 63) break;
        for (int b = 5; b >= 0; b--) bits[idx++] = (val >> b) & 1;
        p++;
    }
    m = 0;
    int pos = 0;
    for (int j = 1; j < n; j++)
        for (int i = 0; i < j; i++) {
            if (pos < idx && bits[pos]) {
                eu[m] = i; ev[m] = j; m++;
            }
            pos++;
        }
    return 1;
}

static void write_graph6(void) {
    putchar('>');
    putchar('>');
    putchar('g');
    putchar('6');
    putchar('\n');
    putchar(63 + n);
    int cur = 0, cnt = 0;
    for (int j = 1; j < n; j++)
        for (int i = 0; i < j; i++) {
            int adj = 0;
            for (int e = 0; e < m; e++)
                if ((eu[e] == i && ev[e] == j) || (eu[e] == j && ev[e] == i)) adj = 1;
            cur = (cur << 1) | adj; cnt++;
            if (cnt == 6) { putchar(63 + cur); cur = 0; cnt = 0; }
        }
    if (cnt) putchar(63 + (cur << (6 - cnt)));
    putchar('\n');
}

/* write edge mask as canonical vertex sequence a-b-c */
static void write_path(uint64_t P) {
    int dg[MAXN];
    memset(dg, 0, sizeof dg);
    uint64_t W = P;
    while (W) {
        int e = __builtin_ctzll(W);
        W &= W - 1;
        dg[eu[e]]++; dg[ev[e]]++;
    }
    int start = -1;
    for (int v = 0; v < n; v++)
        if (dg[v] == 1) { if (start < 0 || v < start) start = v; }
    if (start < 0) start = __builtin_ctzll(P) < 0 ? 0 : eu[__builtin_ctzll(P)];
    printf("%d", start);
    int cur = start;
    uint64_t rem = P;
    while (rem) {
        int nxt = -1;
        for (int i = 0; i < incd[cur]; i++) {
            int f = inc[cur][i];
            if ((rem >> f) & 1) { nxt = eu[f] == cur ? ev[f] : eu[f]; rem &= ~(1ULL << f); break; }
        }
        if (nxt < 0) break;
        printf("-%d", nxt);
        cur = nxt;
    }
}

int main(int argc, char **argv) {
    int exact = 1;       /* 1 = exact mu; 0 = test mu <= ceil(n/2); 2 = single search at --at k */
    int at_k = 0;
    int want_cert = 1;
    memo_cap = 1ULL << 22;
    memo_limit = memo_cap * 7 / 10;
    memo = calloc(memo_cap, sizeof(uint64_t));
    if (!memo) { fprintf(stderr, "oom\n"); return 1; }
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "--bound")) exact = 0;
        else if (!strcmp(argv[i], "--at")) { exact = 2; at_k = atoi(argv[i + 1]); i++; }
        else if (!strcmp(argv[i], "--nocert")) want_cert = 0;
        else if (!strcmp(argv[i], "--nodelim")) node_limit = strtoull(argv[i + 1], 0, 10), i++;
        else if (!strcmp(argv[i], "--memobits")) { int b = atoi(argv[i + 1]); i++;
            free(memo); memo_cap = 1ULL << b; memo_limit = memo_cap * 7 / 10;
            memo = calloc(memo_cap, sizeof(uint64_t)); }
        else { fprintf(stderr, "unknown arg %s\n", argv[i]); return 1; }
    }
    static char line[8192];
    while (fgets(line, sizeof line, stdin)) {
        if (line[0] == '\n' || line[0] == '\r' || line[0] == 0) continue;
        if (line[0] == '>') continue; /* graph6 header */
        int linelen = strlen(line);
        while (linelen && (line[linelen - 1] == '\n' || line[linelen - 1] == '\r')) line[--linelen] = 0;
        if (read_graph6(line) != 1) { fprintf(stderr, "bad graph6 line\n"); return 1; }
        printf("%s ", line);
        memset(incd, 0, sizeof incd);
        for (int e = 0; e < m; e++) {
            inc[eu[e]][incd[eu[e]]++] = e;
            inc[ev[e]][incd[ev[e]]++] = e;
        }
        fullmask = m == 64 ? ~0ULL : ((1ULL << m) - 1);
        if (m == 0) {
            printf("0 nodes=0\n");
            continue;
        }
        nodes = 0;
        memo_cnt = 0;
        memset(memo, 0, memo_cap * sizeof(uint64_t));
        if (exact == 2) {
            int ok = search(fullmask, at_k, 0);
            if (ok) {
                printf("%d nodes=%llu", sol_depth, (unsigned long long)nodes);
                if (want_cert) {
                    putchar(' ');
                    for (int p = 0; p < sol_depth; p++) { if (p) putchar(';'); write_path(sol[p]); }
                }
                putchar('\n');
            } else {
                printf("FAIL nodes=%llu\n", (unsigned long long)nodes);
            }
            continue;
        }
        int lb = lower_bound_mask(fullmask);
        int limit = exact ? m : (n + 1) / 2;
        int mu = -1;
        for (int k = lb; k <= limit; k++) {
            if (search(fullmask, k, 0)) { mu = k; break; }
            if (node_limit && nodes >= node_limit) break;
        }
        if (!exact) {
            if (mu >= 0 && mu <= (n + 1) / 2) {
                printf("OK %d nodes=%llu", mu, (unsigned long long)nodes);
                if (want_cert) {
                    putchar(' ');
                    for (int p = 0; p < mu; p++) { if (p) putchar(';'); write_path(sol[p]); }
                }
                putchar('\n');
            } else {
                printf("FAIL nodes=%llu\n", (unsigned long long)nodes);
            }
            continue;
        }
        if (mu < 0) { printf("UNK nodes=%llu\n", (unsigned long long)nodes); continue; }
        printf("%d nodes=%llu", mu, (unsigned long long)nodes);
        if (want_cert) {
            putchar(' ');
            for (int p = 0; p < sol_depth; p++) { if (p) putchar(';'); write_path(sol[p]); }
        }
        putchar('\n');
    }
    return 0;
}
