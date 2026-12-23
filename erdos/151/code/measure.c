/*
 * measure.c -- survivor census for the hereditary (tau-deep) search.
 *
 * Reads graph6 graphs on stdin and, for each H given on the command line,
 * counts those with
 *   tau(G) >= |V(G)| - H + 1,
 * the necessary condition for G to be an induced subgraph of a
 * counterexample on n vertices with H(n) = H.  Because of the deletion
 * bound this single-level condition is equivalent to "(D) holds for every
 * induced subgraph", so these counts must equal the per-level counts of
 * code/deepsearch.
 *
 * Usage: measure H [H ...] < graphs.g6
 */
#include "tau.h"

int main(int argc, char **argv)
{
    if (argc < 2) { fprintf(stderr, "usage: measure H [H ...] < graphs.g6\n"); return 1; }
    int nh = argc - 1;
    int Hs[MAXN];
    long long surv[MAXN];
    for (int i = 0; i < nh; i++) { Hs[i] = atoi(argv[i + 1]); surv[i] = 0; }
    long long cnt = 0;
    long long histo[MAXN + 1];
    memset(histo, 0, sizeof histo);
    char line[4096];
    while (fgets(line, sizeof line, stdin)) {
        if (line[0] == '>') continue;
        Graph g;
        if (!g6_parse(line, &g)) continue;
        cnt++;
        int t = tau_exact(&g);
        if (t <= MAXN) histo[t]++;
        for (int i = 0; i < nh; i++)
            if (t >= g.n - Hs[i] + 1) surv[i]++;
    }
    printf("graphs=%lld\n", cnt);
    for (int i = 0; i < nh; i++) printf("H=%d survivors=%lld\n", Hs[i], surv[i]);
    for (int i = 0; i <= MAXN; i++)
        if (histo[i]) printf("tau=%d count=%lld\n", i, histo[i]);
    return 0;
}
