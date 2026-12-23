/* Second independent C_n verifier (C, depth-first search), independent of
 * the Python verifier in ramsey556.py which brute-forces n-subsets and
 * cyclic orders.
 *
 * Input: plain-text colouring, same format as pathcheck.c:
 *   N
 *   m0
 *   i j ...        (m0 edges of colour 0)
 *   m1
 *   ...
 * followed by the target cycle length n on the command line.
 *
 * For each colour a DFS looks for a simple n-cycle: the smallest vertex of
 * the cycle is fixed as the start (every cycle has a unique smallest
 * vertex), then a simple path of n-1 further vertices greater than the
 * start is extended, and closing back to the start is checked.  Any found
 * cycle is printed and the exit code is 1; exit code 0 means no
 * monochromatic C_n.
 */
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

static int N, n;
static uint64_t adj[64];
static int path[64];

static int dfs(int pos, int depth, int start)
{
    int y;
    if (depth == n - 1)
        return (adj[pos] >> start) & 1;
    uint64_t cand = adj[pos] & ~((uint64_t)1 << start);
    /* only vertices greater than the start are used, so returned cycles
     * are simple and the start is the minimum */
    for (y = start + 1; y < N; y++) {
        if (!((cand >> y) & 1))
            continue;
        int used = 0;
        for (int i = 0; i <= depth; i++)
            if (path[i] == y)
                used = 1;
        if (used)
            continue;
        path[depth + 1] = y;
        if (dfs(y, depth + 1, start))
            return 1;
    }
    return 0;
}

int main(int argc, char **argv)
{
    FILE *f = fopen(argv[1], "r");
    int c, i, m, a, b, s;
    if (!f || fscanf(f, "%d", &N) != 1 || N > 64)
        return 2;
    n = atoi(argv[2]);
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
        int found = 0;
        for (s = 0; s + n <= N && !found; s++) {
            path[0] = s;
            if (dfs(s, 0, s)) {
                found = 1;
                printf("colour %d contains C_%d through", c, n);
                for (i = 0; i < n; i++)
                    printf(" %d", path[i]);
                printf("\n");
            }
        }
        if (!found)
            printf("colour %d: no C_%d\n", c, n);
    }
    fclose(f);
    return 0;
}
