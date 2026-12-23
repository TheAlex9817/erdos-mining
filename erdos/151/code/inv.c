/*
 * inv.c -- print "graph6 tau alpha omega" for graph6 graphs on stdin.
 * Feeds the independent Python reference (ref_tau.py).
 */
#include "tau.h"

int main(void)
{
    char line[4096], s[512];
    while (fgets(line, sizeof line, stdin)) {
        if (line[0] == '>') continue;
        Graph g;
        if (!g6_parse(line, &g)) continue;
        g6_print(&g, s);
        printf("%s %d %d %d\n", s, tau_exact(&g), alpha_exact(&g), omega_exact(&g));
    }
    return 0;
}
