/*
 * exhaust.c -- exhaustive check of  tau(G) <= n - H(n)  over ALL graphs
 * of a given order n, supplied as graph6 on stdin (e.g. by nauty geng).
 *
 * H(n) = max{k : R(3,k) <= n} is the least independence number of a
 * triangle-free graph on n vertices (EGT92's r(n)); the Ramsey values
 * R(3,k) = 3, 6, 9, 14, 18, 23, 28, 36 for k = 2..9 (Radziszowski's
 * dynamic survey) give H exactly for n <= 39.
 *
 * Records: the tau histogram, max tau, and every graph attaining
 * tau = n - H(n) (the conjectured maximum), written in graph6 with a
 * flag telling whether it is triangle-free.  Prints a summary.
 *
 * Usage: exhaust n extremal_out.g6 < graphs.g6
 */
#include "tau.h"

int main(int argc, char **argv)
{
    if (argc < 3) { fprintf(stderr, "usage: exhaust n extremal_out.g6 < graphs.g6\n"); return 1; }
    int n = atoi(argv[1]);
    int H = H_of(n);
    FILE *out = fopen(argv[2], "w");
    if (!out) { perror(argv[2]); return 1; }

    long long total = 0, extremal = 0, extremal_tri = 0, bad = 0;
    long long histo[MAXN + 1];
    memset(histo, 0, sizeof histo);
    int maxtau = -1;
    char line[4096], s[512];
    while (fgets(line, sizeof line, stdin)) {
        if (line[0] == '>') continue;
        Graph g;
        if (!g6_parse(line, &g)) continue;
        if (g.n != n) { fprintf(stderr, "wrong order %d\n", g.n); return 1; }
        total++;
        int t = tau_exact(&g);
        histo[t]++;
        if (t > maxtau) maxtau = t;
        if (t > n - H) bad++;                    /* would refute the conjecture */
        if (t == n - H) {
            extremal++;
            int tri = (omega_exact(&g) >= 3);
            if (tri) extremal_tri++;
            g6_print(&g, s);
            fprintf(out, "%s tau=%d omega=%d triangle_free=%d\n", s, t, omega_exact(&g), !tri);
        }
    }
    fclose(out);
    printf("n=%d H(n)=%d n-H=%d\n", n, H, n - H);
    printf("graphs=%lld max_tau=%d extremal=%lld extremal_with_triangle=%lld violations=%lld\n",
           total, maxtau, extremal, extremal_tri, bad);
    for (int i = 0; i <= MAXN; i++)
        if (histo[i]) printf("tau=%d count=%lld\n", i, histo[i]);
    return bad ? 3 : 0;
}
