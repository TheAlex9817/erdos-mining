/* Erdos #556 -- exhaustive search over Toeplitz (translation-invariant)
 * 3-colourings of K_N for monochromatic C_n.
 *
 * A Toeplitz colouring of K_N (vertices Z_N) assigns one colour to every
 * difference d = 1..floor(N/2); the edge {x,y} gets the colour of
 * min((y-x) mod N, (x-y) mod N).  For even N, d = N/2 is a perfect matching.
 * There are 3^floor(N/2) such colourings; this program checks all of them.
 *
 * For a fixed colour difference-set S the graph is a circulant graph on
 * Z_N.  Whether it contains C_n is decided exactly by a depth-first
 * search for a simple n-cycle through vertex 0 (the graph is vertex
 * transitive, so a cycle exists iff one through 0 exists), with
 *   - a bipartite shortcut: a bipartite graph has no odd cycle,
 *   - memoization over the 2^floor(N/2) difference sets plus monotonicity
 *     (a superset of a set containing C_n contains C_n),
 *   - a node budget: if exceeded the set is reported UNDECIDED, never
 *     silently treated as cycle-free.
 *
 * Usage:
 *   toeplitz N n search     find and print a Toeplitz colouring without
 *                          monochromatic C_n (if one exists), else count 0
 *   toeplitz N n exhaust    check all 3^floor(N/2) colourings, count the
 *                          good ones (0 expected at the Ramsey number)
 *   toeplitz N n single M0 M1 M2
 *                          check the colouring given by three difference
 *                          sets (decimal bit masks)
 *
 * Exit code: 0 = completed all decisions, 3 = some set UNDECIDED.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

typedef uint64_t u64;

static int N, n, half, nd;
static u64 adj[64];
static int8_t *memo;              /* -1 unknown, 0 no C_n, 1 has C_n, -2 undecided */
static long long dfs_nodes, dfs_cap = 4000000000LL;
static int steps[128], nsteps;
static long long memo_free, memo_has, memo_undecided;

static int build_adj(u64 mask)
{
    int d, x;
    memset(adj, 0, sizeof(adj[0]) * N);
    nsteps = 0;
    for (d = 1; d <= half; d++) {
        if (!((mask >> (d - 1)) & 1))
            continue;
        if (2 * d == N) {
            steps[nsteps++] = d;              /* single direction */
        } else {
            steps[nsteps++] = d;
            steps[nsteps++] = N - d;
        }
        for (x = 0; x < N; x++) {
            int y = (x + d) % N;
            adj[x] |= (u64)1 << y;
            adj[y] |= (u64)1 << x;
        }
    }
    return nsteps;
}

/* 2-colouring BFS; returns 1 iff the graph is bipartite */
static int bipartite(void)
{
    int col[64], queue[64], qh = 0, qt = 0, v;
    memset(col, -1, sizeof(col));
    col[0] = 0;
    queue[qt++] = 0;
    while (qh < qt) {
        v = queue[qh++];
        u64 nb = adj[v];
        while (nb) {
            int w = __builtin_ctzll(nb);
            nb &= nb - 1;
            if (col[w] < 0) {
                col[w] = 1 - col[v];
                queue[qt++] = w;
            } else if (col[w] == col[v]) {
                return 0;
            }
        }
    }
    return 1;
}

/* DFS for a simple cycle of length n through vertex 0.
 * Returns 1 found, 0 not found, -1 budget exceeded.
 * The first step is restricted to positive differences (reflection of the
 * cycle through 0 maps a cycle to one with the first step negated). */
static int dfs(int pos, u64 visited, int depth)
{
    int i;
    if (++dfs_nodes > dfs_cap)
        return -1;
    if (depth == n - 1) {
        return (adj[pos] >> 0) & 1;
    }
    for (i = 0; i < nsteps; i++) {
        int y = (pos + steps[i]) % N;
        u64 bit = (u64)1 << y;
        if (visited & bit)
            continue;
        if (depth == 0 && steps[i] > half)
            continue;                /* reflection symmetry break */
        int r = dfs(y, visited | bit, depth + 1);
        if (r != 0)
            return r;
    }
    return 0;
}

static int check_mask(u64 mask)
{
    int b, r;
    if (memo[mask] != -1)
        return memo[mask];
    /* monotonicity: an immediate subset known to contain C_n */
    for (b = 0; b < nd; b++) {
        if (((mask >> b) & 1) && memo[mask & ~((u64)1 << b)] == 1) {
            memo[mask] = 1;
            memo_has++;
            return 1;
        }
    }
    build_adj(mask);
    if ((n & 1) && bipartite()) {
        memo[mask] = 0;
        memo_free++;
        return 0;
    }
    dfs_nodes = 0;
    r = dfs(0, 1, 0);
    if (r < 0) {
        memo[mask] = -2;
        memo_undecided++;
        return -2;
    }
    memo[mask] = (int8_t)r;
    if (r)
        memo_has++;
    else
        memo_free++;
    return r;
}

static void print_mask(u64 mask)
{
    int d, first = 1;
    printf("{");
    for (d = 1; d <= half; d++)
        if ((mask >> (d - 1)) & 1) {
            printf("%s%d", first ? "" : ",", d);
            first = 0;
        }
    printf("}");
}

int main(int argc, char **argv)
{
    int i, undec = 0;
    long long total = 1, good = 0, first_good = -1;
    u64 masks[3] = {0, 0, 0};
    if (argc < 4) {
        fprintf(stderr, "usage: %s N n search|exhaust|single [M0 M1 M2]\n", argv[0]);
        return 2;
    }
    N = atoi(argv[1]);
    n = atoi(argv[2]);
    half = N / 2;
    nd = half;
    if (N > 63 || n > N)
        return 2;
    memo = malloc(((size_t)1 << nd) * sizeof(int8_t));
    if (!memo || nd > 20) {
        fprintf(stderr, "nd=%d too large for memo table\n", nd);
        return 2;
    }
    memset(memo, -1, (size_t)1 << nd);

    for (i = 0; i < half; i++)
        total *= 3;

    if (!strcmp(argv[3], "single")) {
        if (argc < 7)
            return 2;
        for (i = 0; i < 3; i++) {
            masks[i] = strtoull(argv[4 + i], NULL, 0);
            int r = check_mask(masks[i]);
            print_mask(masks[i]);
            printf(" -> %s\n", r == 1 ? "has C_n" : r == 0 ? "C_n-free" : "UNDECIDED");
            if (r != 0)
                good = -1;
        }
        return good == -1 ? 1 : 0;
    }

    /* compute every set once (increasing numeric order respects subsets) */
    for (u64 m = 0; m < ((u64)1 << nd); m++)
        check_mask(m);

    if (!strcmp(argv[3], "freelist")) {
        for (u64 m = 0; m < ((u64)1 << nd); m++)
            if (memo[m] == 0) {
                print_mask(m);
                printf("\n");
            }
        return 0;
    }

    for (long long counter = 0; counter < total; counter++) {
        long long c = counter;
        masks[0] = masks[1] = masks[2] = 0;
        for (i = 0; i < nd; i++) {
            masks[c % 3] |= (u64)1 << i;
            c /= 3;
        }
        if (memo[masks[0]] == 0 && memo[masks[1]] == 0 && memo[masks[2]] == 0) {
            good++;
            if (first_good < 0)
                first_good = counter;
            if (!strcmp(argv[3], "search")) {
                printf("witness: ");
                for (i = 0; i < 3; i++) {
                    print_mask(masks[i]);
                    printf(" ");
                }
                printf("\n");
            }
        }
        if (memo[masks[0]] == -2 || memo[masks[1]] == -2 || memo[masks[2]] == -2)
            undec++;
    }

    printf("N=%d n=%d differences=%d colourings=%lld good=%lld undecided-colourings=%lld\n",
           N, n, nd, total, good, undec);
    printf("difference sets: free=%lld has-C_n=%lld undecided=%lld\n",
           memo_free, memo_has, memo_undecided);
    return undec ? 3 : 0;
}
