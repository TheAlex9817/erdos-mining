/*
 * control.c -- control graphs with hand-known invariants.
 *
 * For every control graph we print graph6, tau, alpha, omega.  Expected:
 *   K_n      : tau = 1 (n >= 2), alpha = 1, omega = n
 *   empty_n  : tau = 0, alpha = n, omega = 1
 *   C_n      : triangle-free, tau = n - alpha
 *   Petersen : triangle-free, tau = 10 - 4 = 6
 *   Wagner M8: triangle-free, tau = 8 - alpha
 * and, for every triangle-free graph, tau == n - alpha (EGT92 Lemma 1(b)).
 */
#include "tau.h"

static Graph make(int n) { Graph g; memset(&g, 0, sizeof g); g.n = n; return g; }
static void add(Graph *g, int u, int v) { g->adj[u] |= 1ULL << v; g->adj[v] |= 1ULL << u; }

int main(void)
{
    char s[256];
    for (int n = 2; n <= 9; n++) {
        Graph g = make(n);
        for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++) add(&g, i, j);
        g6_print(&g, s);
        printf("K%d %s tau=%d alpha=%d omega=%d\n", n, s, tau_exact(&g), alpha_exact(&g), omega_exact(&g));
    }
    for (int n = 1; n <= 9; n++) {
        Graph g = make(n);
        g6_print(&g, s);
        printf("E%d %s tau=%d alpha=%d omega=%d\n", n, s, tau_exact(&g), alpha_exact(&g), omega_exact(&g));
    }
    for (int n = 3; n <= 12; n++) {
        Graph g = make(n);
        for (int i = 0; i < n; i++) add(&g, i, (i + 1) % n);
        g6_print(&g, s);
        printf("C%d %s tau=%d alpha=%d omega=%d\n", n, s, tau_exact(&g), alpha_exact(&g), omega_exact(&g));
    }
    {   /* Petersen graph: outer C5, inner star C5, spokes */
        Graph g = make(10);
        for (int i = 0; i < 5; i++) { add(&g, i, (i + 1) % 5); add(&g, 5 + i, 5 + (i + 2) % 5); add(&g, i, 5 + i); }
        g6_print(&g, s);
        printf("Petersen %s tau=%d alpha=%d omega=%d\n", s, tau_exact(&g), alpha_exact(&g), omega_exact(&g));
    }
    {   /* Wagner / Moebius ladder M8: C8 plus the four main diagonals */
        Graph g = make(8);
        for (int i = 0; i < 8; i++) add(&g, i, (i + 1) % 8);
        for (int i = 0; i < 4; i++) add(&g, i, i + 4);
        g6_print(&g, s);
        printf("Wagner %s tau=%d alpha=%d omega=%d\n", s, tau_exact(&g), alpha_exact(&g), omega_exact(&g));
    }
    {   /* 8-vertex (3,4)-Ramsey graph: C8 + diagonals 0-4, 2-6 is not alpha 3;
           use the Mobius ladder? alpha(Wagner)=4. Use C5 + C5 minus matching? */
        /* The unique triangle-free graph on 8 vertices with alpha = 3:
           take C5 on 0..4 and triangle-free on 5,6,7 with alpha contribution 0? no.
           Use the graph = K_{3,3}? alpha = 4. Simpler: take the 8-cycle plus
           chords 0-2, 2-4, 4-6, 6-0 (two squares) -- check alpha below. */
        Graph g = make(8);
        for (int i = 0; i < 8; i++) add(&g, i, (i + 1) % 8);
        add(&g, 0, 2); add(&g, 2, 4); add(&g, 4, 6); add(&g, 6, 0);
        g6_print(&g, s);
        printf("Ramsey8? %s tau=%d alpha=%d omega=%d\n", s, tau_exact(&g), alpha_exact(&g), omega_exact(&g));
    }
    return 0;
}
