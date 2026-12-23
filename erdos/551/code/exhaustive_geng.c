/*
 * exhaustive_geng.c -- exhaustive check of R(C_k,K_n) > N over all graphs
 * on N vertices, fed by nauty geng as graph6 lines on stdin.
 *
 * R(C_k,K_n) > N iff some graph on N vertices has no k-cycle and no
 * independent set of size n (independence number < n).
 *
 * Usage: geng [any sound superset filter] N | ./exhaustive_geng N k n [maxwitness]
 *
 * For every input graph it decides exactly whether the graph contains a
 * k-cycle and whether it contains an independent n-set.  A graph with
 * neither is a witness for R(C_k,K_n) > N.  Exhaustion is inherited from geng over all
 * graphs of the requested class; the caller must pass a class that contains
 * every graph we care about (or no filter at all).
 *
 * Independent implementation: bitmask adjacency, C, no code shared with the
 * Python SAT encoding.
 */
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>

static int N, K, M;                 /* vertices, cycle length, clique size */
static uint64_t adj[64];
static long long nread = 0, ngood = 0, nwit = 0;
static int maxwitness = 10;

static int parse_graph6(const char *s) {
    int nn = (int)s[0] - 63;
    if (nn != N) { fprintf(stderr, "bad n %d\n", nn); exit(2); }
    memset(adj, 0, sizeof adj);
    int idx = 1, bits = 0, cur = 0;
    for (int j = 1; j < nn; j++) {
        for (int i = 0; i < j; i++) {
            if (bits == 0) {
                if (!s[idx]) { fprintf(stderr, "short graph6\n"); exit(2); }
                cur = (int)s[idx++] - 63;
                bits = 6;
            }
            int b = (cur >> (bits - 1)) & 1;
            bits--;
            if (b) { adj[i] |= 1ULL << j; adj[j] |= 1ULL << i; }
        }
    }
    return 0;
}

/* Is there a k-cycle?  Start each cycle at its minimum vertex s. */
static int dfs_cycle(int s, int u, int depth, uint64_t vis) {
    if (depth == K) return (int)((adj[u] >> s) & 1ULL);
    uint64_t cand = adj[u] & ~vis & ~((1ULL << (s + 1)) - 1ULL);
    while (cand) {
        int w = __builtin_ctzll(cand);
        cand &= cand - 1;
        if (dfs_cycle(s, w, depth + 1, vis | (1ULL << w))) return 1;
    }
    return 0;
}

static int has_ck(void) {
    for (int s = 0; s < N; s++)
        if (dfs_cycle(s, s, 1, 1ULL << s)) return 1;
    return 0;
}

static int has_indep_n(void) {
    if (M > N) return 0;
    uint64_t sub = (1ULL << M) - 1;
    uint64_t limit = 1ULL << N;
    while (sub < limit) {
        int ok = 1;
        uint64_t t = sub;
        while (t) {
            int v = __builtin_ctzll(t);
            t &= t - 1;
            if ((adj[v] & sub) != 0) { ok = 0; break; }
        }
        if (ok) return 1;
        /* Gosper next combination */
        uint64_t c = sub & (~sub + 1ULL);
        uint64_t r = sub + c;
        sub = (((r ^ sub) >> 2) / c) | r;
    }
    return 0;
}

static void print_edges(void) {
    printf("edges");
    for (int i = 0; i < N; i++)
        for (int j = i + 1; j < N; j++)
            if ((adj[i] >> j) & 1ULL) printf(" %d-%d", i, j);
    printf("\n");
}

int main(int argc, char **argv) {
    if (argc < 4) {
        fprintf(stderr, "usage: exhaustive_geng N k n [maxwitness]\n");
        return 2;
    }
    N = atoi(argv[1]); K = atoi(argv[2]); M = atoi(argv[3]);
    if (argc > 4) maxwitness = atoi(argv[4]);
    if (N > 63 || K > N || M > N) return 2;
    char line[4096];
    while (fgets(line, sizeof line, stdin)) {
        int len = (int)strlen(line);
        while (len && (line[len - 1] == '\n' || line[len - 1] == '\r')) line[--len] = 0;
        if (!len || line[0] == '>') continue;   /* geng header lines */
        parse_graph6(line);
        nread++;
        if (!has_ck() && !has_indep_n()) {
            ngood++;
            if (nwit < maxwitness) {
                nwit++;
                printf("WITNESS %s\n", line);
                print_edges();
            }
        }
    }
    printf("SUMMARY N=%d k=%d n=%d graphs_read=%lld graphs_without_C%d_and_indep%d=%lld witnesses_printed=%lld\n",
           N, K, M, nread, K, M, ngood, nwit);
    return ngood == 0 ? 0 : 1;
}
