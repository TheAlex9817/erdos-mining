/*
 * cyclecheck.c -- exact simple-cycle length detection and counting.
 *
 * Independent implementation for Erdos #64 certificates. Every simple cycle
 * is enumerated exactly once, rooted at its least vertex s: we extend simple
 * paths whose internal vertices are all > s, and close back to s. No
 * heuristics, no sampling: the output is exact.
 *
 * Usage:
 *   cyclecheck check  <graph> <L1,L2,...>  exit 0 if NO cycle of those lengths,
 *                                          exit 1 (and prints witnesses) if one exists
 *   cyclecheck powers <graph>              check every 2^k (k>=2) with 2^k <= n
 *   cyclecheck count  <graph> <Lmax>       count cycles per length 3..Lmax
 *   cyclecheck degrees <graph>             print the degree sequence
 *
 * Graph format (plain text): "n m" then m lines "u v", 0-indexed vertices.
 *
 * Build: gcc -O2 -o cyclecheck cyclecheck.c
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static int n, m;
static unsigned char *adj;      /* n*n adjacency matrix */
static int *deg;
static int *nbrs;               /* n * maxdeg flattened neighbor lists */
static int maxdeg;

#define ADJ(u, v) adj[(size_t)(u) * n + (v)]

static void die(const char *msg) { fprintf(stderr, "error: %s\n", msg); exit(2); }

static void load(const char *path) {
    FILE *f = fopen(path, "r");
    if (!f) die("cannot open graph");
    if (fscanf(f, "%d %d", &n, &m) != 2) die("bad header");
    if (n <= 0 || n > 65536) die("bad n");
    adj = calloc((size_t)n * n, 1);
    deg = calloc(n, sizeof(int));
    if (!adj || !deg) die("oom");
    for (int i = 0; i < m; i++) {
        int u, v;
        if (fscanf(f, "%d %d", &u, &v) != 2) die("bad edge");
        if (u < 0 || v < 0 || u >= n || v >= n || u == v) die("bad edge");
        if (ADJ(u, v)) continue;      /* ignore duplicate, report later if wanted */
        ADJ(u, v) = ADJ(v, u) = 1;
        deg[u]++; deg[v]++;
    }
    fclose(f);
    maxdeg = 1;
    for (int i = 0; i < n; i++) if (deg[i] > maxdeg) maxdeg = deg[i];
    nbrs = malloc((size_t)n * maxdeg * sizeof(int));
    if (!nbrs) die("oom");
    for (int i = 0; i < n; i++) {
        int k = 0;
        for (int j = 0; j < n; j++) if (ADJ(i, j)) nbrs[(size_t)i * maxdeg + (k++)] = j;
        if (k != deg[i]) die("internal");
    }
}

/* ---------- exact cycle search ---------- */
static int inpath[65536];
static int path[65536];
static int dist_to_start[65536];
static int *bfs_queue;
static uint64_t found_count[65537];  /* per length */
static int targets[65537];           /* 1 if length is a target */
static int max_target;
static int stop_on_first;
static int check_failed;

/* BFS distances from s in the full graph (lower bound to close a path) */
static void bfs_from(int s) {
    for (int i = 0; i < n; i++) dist_to_start[i] = -1;
    int qh = 0, qt = 0;
    bfs_queue[qt++] = s; dist_to_start[s] = 0;
    while (qh < qt) {
        int u = bfs_queue[qh++];
        for (int k = 0; k < deg[u]; k++) {
            int w = nbrs[(size_t)u * maxdeg + k];
            if (dist_to_start[w] < 0) { dist_to_start[w] = dist_to_start[u] + 1; bfs_queue[qt++] = w; }
        }
    }
}

static void dfs(int s, int v, int d) {
    /* path s..v has d edges, all internal vertices > s.
     * Adding the closing edge v-s gives a cycle of length d+1.
     * Every cycle is enumerated exactly twice (once per direction). */
    if (d >= 2 && ADJ(v, s)) {
        int len = d + 1;
        if (targets[len]) {
            found_count[len]++;
            if (stop_on_first) { check_failed = 1; }
        }
    }
    if (d + 1 >= max_target) return;
    if (dist_to_start[v] < 0) return;
    /* prune: shortest completion of this path into a cycle is d + dist(v,s) */
    if (d + dist_to_start[v] > max_target) return;
    for (int k = 0; k < deg[v]; k++) {
        int w = nbrs[(size_t)v * maxdeg + k];
        if (w <= s || inpath[w]) continue;
        int nd = d + 1;
        if (nd + dist_to_start[w] > max_target) continue;
        inpath[w] = 1; path[nd] = w;
        dfs(s, w, nd);
        inpath[w] = 0;
        if (stop_on_first && check_failed) return;
    }
}

static void run_search(int stop_first) {
    stop_on_first = stop_first;
    check_failed = 0;
    memset(found_count, 0, sizeof(found_count));
    bfs_queue = malloc((size_t)n * sizeof(int));
    if (!bfs_queue) die("oom");
    for (int s = 0; s < n && !(stop_on_first && check_failed); s++) {
        bfs_from(s);
        inpath[s] = 1; path[0] = s;
        dfs(s, s, 0);
        inpath[s] = 0;
    }
    free(bfs_queue);
}

int main(int argc, char **argv) {
    if (argc < 3) {
        fprintf(stderr, "usage: %s {check|powers|count|degrees} <graph> [arg]\n", argv[0]);
        return 2;
    }
    load(argv[2]);

    if (!strcmp(argv[1], "degrees")) {
        for (int i = 0; i < n; i++) printf("%d%s", deg[i], i + 1 < n ? " " : "\n");
        int mind = deg[0];
        for (int i = 1; i < n; i++) if (deg[i] < mind) mind = deg[i];
        printf("n=%d m=%d min_degree=%d max_degree=%d\n", n, m, mind, maxdeg);
        return 0;
    }
    if (!strcmp(argv[1], "check") || !strcmp(argv[1], "powers")) {
        memset(targets, 0, sizeof(targets));
        max_target = 0;
        if (!strcmp(argv[1], "powers")) {
            for (int L = 4; L <= n; L *= 2) { targets[L] = 1; if (L > max_target) max_target = L; }
            printf("checking powers of two <= %d:", n);
            for (int L = 4; L <= n; L *= 2) printf(" %d", L);
            printf("\n");
        } else {
            char *tok = strtok(argv[3], ",");
            while (tok) {
                int L = atoi(tok);
                if (L < 3 || L > n) { fprintf(stderr, "length %d out of range\n", L); return 2; }
                targets[L] = 1; if (L > max_target) max_target = L;
                tok = strtok(NULL, ",");
            }
        }
        run_search(0);   /* full exact enumeration of every target length */
        int bad = 0;
        for (int L = 3; L <= max_target; L++) if (targets[L] && found_count[L]) {
            printf("FOUND cycle of length %d: %llu occurrences\n", L, (unsigned long long)(found_count[L] / 2));
            bad = 1;
        }
        if (!bad) { printf("NO cycle of the checked lengths (exact enumeration)\n"); return 0; }
        return 1;
    }
    if (!strcmp(argv[1], "count")) {
        int Lmax = argc > 3 ? atoi(argv[3]) : n;
        if (Lmax > n) Lmax = n;
        memset(targets, 0, sizeof(targets));
        for (int L = 3; L <= Lmax; L++) targets[L] = 1;
        max_target = Lmax;
        run_search(0);
        uint64_t total = 0;
        for (int L = 3; L <= Lmax; L++) if (found_count[L]) {
            printf("len %d: %llu\n", L, (unsigned long long)(found_count[L] / 2));
            total += found_count[L] / 2;
        }
        printf("total cycles up to length %d: %llu\n", Lmax, (unsigned long long)total);
        return 0;
    }
    fprintf(stderr, "unknown mode %s\n", argv[1]);
    return 2;
}
