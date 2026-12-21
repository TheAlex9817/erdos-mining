/* Randomized equivalence test: clique_rec vs brute force on all graphs with
 * up to 10 vertices, every need.  Uses the exact production code from
 * lensc3.c (included, not copied). */
#define main engine_main
#include "lensc3.c"
#undef main
#include <stdlib.h>

static int brute(unsigned *adj, int V, int need) {
    for (int m = 0; m < (1 << V); m++) {
        if (__builtin_popcount(m) < need) continue;
        int ok = 1;
        for (int a = 0; a < V && ok; a++) if (m >> a & 1)
            for (int b = a + 1; b < V && ok; b++) if (m >> b & 1)
                if (!(adj[a] >> b & 1)) ok = 0;
        if (ok) return 1;
    }
    return 0;
}
int main(void) {
    srand(12345);
    long checks = 0; int bad = 0;
    for (int trial = 0; trial < 200000; trial++) {
        int V = 2 + rand() % 9;
        unsigned adj[MAXV] = {0};
        for (int a = 0; a < V; a++)
            for (int b = a + 1; b < V; b++)
                if (rand() & 1) { adj[a] |= 1u << b; adj[b] |= 1u << a; }
        for (int need = 1; need <= V + 1; need++) {
            int x = clique_rec(adj, (1u << V) - 1u, need);
            int y = brute(adj, V, need);
            checks++;
            if (x != y) { bad++; printf("MISMATCH V=%d need=%d got=%d brute=%d\n", V, need, x, y); }
        }
    }
    printf("%ld comparisons, %d mismatches -> %s\n", checks, bad, bad ? "FAIL" : "ALL PASS");
    return bad != 0;
}
