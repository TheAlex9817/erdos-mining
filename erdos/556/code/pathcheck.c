/* Exact longest simple path per colour class, by subset DP.
 *
 * Input (plain text, produced by constructions.py):
 *   N
 *   m0
 *   i j            (m0 lines)
 *   m1
 *   ...
 * For each of the three colour classes: dp[S] is a bitmask of the possible
 * endpoints of a simple path whose vertex set is exactly S.  The length of
 * the longest path (in vertices) is reported per colour.  A graph with
 * longest path < n vertices contains no C_n.
 *
 * Feasible for N <= 24 (2^N * 4 bytes; N=24 is 64 MiB per colour).
 */
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

static int N;
static uint64_t adj[24];

int main(int argc, char **argv)
{
    FILE *f = fopen(argv[1], "r");
    int c, i, m, a, b, v, u;
    if (!f || fscanf(f, "%d", &N) != 1 || N > 24)
        return 2;
    for (c = 0; c < 3; c++) {
        memset(adj, 0, sizeof(adj));
        if (fscanf(f, "%d", &m) != 1)
            return 2;
        for (i = 0; i < m; i++) {
            if (fscanf(f, "%d %d", &a, &b) != 2)
                return 2;
            adj[a] |= (uint64_t)1 << b;
            adj[b] |= (uint64_t)1 << a;
        }
        size_t size = (size_t)1 << N;
        uint32_t *reach = calloc(size, sizeof(uint32_t));
        if (!reach)
            return 3;
        for (v = 0; v < N; v++)
            reach[(size_t)1 << v] = (uint32_t)1 << v;
        int best = 1;
        for (size_t S = 1; S < size; S++) {
            uint32_t ep = reach[S];
            if (!ep)
                continue;
            int pc = __builtin_popcountll(S);
            if (pc > best)
                best = pc;
            while (ep) {
                v = __builtin_ctz(ep);
                ep &= ep - 1;
                uint64_t cand = adj[v] & ~(uint64_t)S;
                while (cand) {
                    u = __builtin_ctzll(cand);
                    cand &= cand - 1;
                    reach[S | ((size_t)1 << u)] |= (uint32_t)1 << u;
                }
            }
        }
        printf("colour %d: %d vertices, longest path %d vertices%s\n",
               c, N, best, best < N ? "" : " (Hamiltonian path)");
        free(reach);
    }
    fclose(f);
    return 0;
}
