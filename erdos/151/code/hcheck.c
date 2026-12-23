/*
 * hcheck.c -- exhaustive determination of H(n) for small n.
 *
 * H(n) = max{k : every triangle-free graph on n vertices has an
 * independent set of k vertices} = min{ alpha(F) : F triangle-free, |F| = n }.
 *
 * Reads triangle-free graph6 graphs of order n on stdin (nauty: geng -t n)
 * and reports the minimum of alpha, the number of graphs attaining it, and
 * a witness.  For n <= 13 this recomputes H(n) from scratch; the result
 * must match the Ramsey-number table (H = 3 for 6..8, 4 for 9..13).
 *
 * Usage: hcheck n < tri_free.g6
 */
#include "tau.h"

int main(int argc, char **argv)
{
    if (argc < 2) { fprintf(stderr, "usage: hcheck n < graphs.g6\n"); return 1; }
    int n = atoi(argv[1]);
    long long total = 0, atmin = 0;
    int mina = n + 1;
    char wit[512] = "-";
    char line[4096];
    while (fgets(line, sizeof line, stdin)) {
        if (line[0] == '>') continue;
        Graph g;
        if (!g6_parse(line, &g)) continue;
        total++;
        int a = alpha_exact(&g);
        if (a < mina) { mina = a; atmin = 1; g6_print(&g, wit); }
        else if (a == mina) atmin++;
    }
    printf("n=%d triangle_free_graphs=%lld min_alpha=%d graphs_at_min=%lld witness=%s\n",
           n, total, mina, atmin, wit);
    printf("H(%d)=%d table=%d %s\n", n, mina, H_of(n), mina == H_of(n) ? "MATCH" : "MISMATCH");
    return 0;
}
