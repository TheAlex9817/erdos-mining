/* blowup.c -- exact bipartization number of every complete blow-up of C5 on N
 * vertices (N = 5, 10, 15): all compositions of N into 5 nonnegative parts.
 * MaxCut by brute force over all 2^(N-1) cuts (vertex 0 fixed on one side).
 * For N=15 this is a partial check of the n=3 case of Erdos #23: the balanced
 * blow-up C5[3] is the natural tight example.
 */
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>

#define MAXN 15
static int N, part[5], start[5], nv;
static uint16_t adj[MAXN];

static void build(void) {
    nv = 0;
    for (int i = 0; i < 5; i++) { start[i] = nv; nv += part[i]; }
    memset(adj, 0, sizeof adj);
    for (int i = 0; i < 5; i++) {
        int j = (i + 1) % 5;
        for (int a = 0; a < part[i]; a++)
            for (int b = 0; b < part[j]; b++) {
                int u = start[i] + a, v = start[j] + b;
                adj[u] |= (uint16_t)(1u << v);
                adj[v] |= (uint16_t)(1u << u);
            }
    }
}

static int maxcut(void) {
    int best = -1;
    uint32_t lim = 1u << (nv - 1);
    for (uint32_t mask = 0; mask < lim; mask++) {
        uint32_t S = 1u | (mask << 1);
        int cut = 0;
        for (int i = 0; i < nv; i++) if (S >> i & 1)
            cut += __builtin_popcount((unsigned)(adj[i] & (uint16_t)~S));
        if (cut > best) best = cut;
    }
    return best;
}

static int maxb = -1, narg, bestpart[5];

static void rec(int i, int left) {
    if (i == 4) {
        part[4] = left;
        build();
        int m = 0;
        for (int v = 0; v < nv; v++) m += __builtin_popcount(adj[v]);
        m /= 2;
        int b = m - maxcut();
        if (b > maxb) { maxb = b; narg = 1; memcpy(bestpart, part, sizeof part); }
        else if (b == maxb) narg++;
        return;
    }
    for (int x = 0; x <= left; x++) { part[i] = x; rec(i + 1, left - x); }
}

int main(int argc, char **argv) {
    N = argc > 1 ? atoi(argv[1]) : 15;
    if (N < 1 || N > MAXN) { fprintf(stderr, "N in 1..%d\n", MAXN); return 1; }
    maxb = -1; narg = 0;
    rec(0, N);
    printf("blowup N %d maxbip %d attained by %d composition(s), e.g. (%d,%d,%d,%d,%d)\n",
           N, maxb, narg, bestpart[0], bestpart[1], bestpart[2], bestpart[3], bestpart[4]);
    return 0;
}
