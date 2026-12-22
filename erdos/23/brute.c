/* brute.c -- independent cross-check of the triangle-free counts for n<=7.
 * Enumerates every labelled graph by edge subsets, keeps triangle-free ones,
 * and canonicalises by the minimum adjacency bit string over all permutations
 * that respect the degree multiset: deliberately simple and separate from
 * tfg's equitable refinement.
 */
#include <stdio.h>
#include <stdint.h>
#include <string.h>

#define MAXN 7

static int n, adj[MAXN], deg[MAXN], sd[MAXN];
static int perm[MAXN], used[MAXN];
static unsigned long long best;

static unsigned long long keyOf(void) {
    unsigned long long k = 0;
    int pos = 0;
    for (int j = 1; j < n; j++)
        for (int i = 0; i < j; i++, pos++)
            if ((adj[perm[i]] >> perm[j]) & 1) k |= 1ULL << pos;
    return k;
}

static void rec(int p) {
    if (p == n) { unsigned long long k = keyOf(); if (k < best) best = k; return; }
    for (int v = 0; v < n; v++) {
        if (used[v] || deg[v] != sd[p]) continue;
        used[v] = 1; perm[p] = v;
        rec(p + 1);
        used[v] = 0;
    }
}

static unsigned long long canon(void) { best = ~0ULL; memset(used, 0, sizeof used); rec(0); return best; }

int main(void) {
    for (n = 1; n <= MAXN; n++) {
        int E = n * (n - 1) / 2;
        int eu[32], ev[32], k = 0;
        for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++) { eu[k] = i; ev[k] = j; k++; }
        unsigned long long seen[4096];
        int ns = 0;
        for (unsigned long mask = 0; mask < (1UL << E); mask++) {
            memset(adj, 0, sizeof adj);
            for (int e = 0; e < E; e++) if (mask >> e & 1) {
                adj[eu[e]] |= 1 << ev[e];
                adj[ev[e]] |= 1 << eu[e];
            }
            int tri = 0;
            for (int i = 0; i < n && !tri; i++)
                for (int j = i + 1; j < n; j++)
                    if ((adj[i] >> j & 1) && (adj[i] & adj[j])) { tri = 1; break; }
            if (tri) continue;
            for (int i = 0; i < n; i++) {
                deg[i] = 0;
                for (int j = 0; j < n; j++) if (adj[i] >> j & 1) deg[i]++;
                sd[i] = deg[i];
            }
            for (int a = 0; a < n; a++) for (int b = a + 1; b < n; b++) if (sd[b] < sd[a]) { int z = sd[a]; sd[a] = sd[b]; sd[b] = z; }
            unsigned long long key = canon();
            int f = 0;
            for (int s = 0; s < ns; s++) if (seen[s] == key) { f = 1; break; }
            if (!f) { if (ns >= 4096) { printf("overflow\n"); return 1; } seen[ns++] = key; }
        }
        printf("brute n %d count %d\n", n, ns);
    }
    return 0;
}
