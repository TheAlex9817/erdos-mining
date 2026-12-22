/* Exhaustive checker for Erdős #128 (finite form).
 * For each graph6 graph on n vertices, check whether EVERY vertex subset V'
 * with 2|V'|+1 >= n spans more than n^2/50 edges (50*e > n^2).
 * Since e(V') is monotone under adding vertices, only |V'| = floor(n/2) matters.
 * Prints any counterexample (triangle-free graph, but triangle-freeness is
 * checked separately by the caller/generator).
 */
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

static int n, m;
static long long rq;
static uint32_t adj[32];

static int decode_g6(const char *s) {
    const unsigned char *p = (const unsigned char *)s;
    if (*p == '>') return -1;
    n = *p++ - 63;
    if (n < 0 || n > 32) return -1;
    for (int v = 0; v < n; v++) adj[v] = 0;
    if (n <= 1) return n;
    long long bits = (long long)n * (n - 1) / 2;
    long long bit = 0;
    int v = 1, w = 0;
    while (bit < bits) {
        unsigned char c = *p++;
        if (!c) return -1;
        int val = c - 63;
        for (int k = 5; k >= 0 && bit < bits; k--) {
            int b = (val >> k) & 1;
            if (b) { adj[v] |= 1u << w; adj[w] |= 1u << v; }
            bit++;
            w++;
            if (w == v) { v++; w = 0; }
        }
    }
    return n;
}

int main(void) {
    char line[8192];
    long long cnt = 0, hits = 0;
    while (fgets(line, sizeof line, stdin)) {
        int L = strlen(line);
        while (L && (line[L-1] == '\n' || line[L-1] == '\r')) line[--L] = 0;
        if (!L || line[0] == '>') continue;
        if (decode_g6(line) < 2) continue;
        cnt++;
        m = n / 2;
        rq = (long long)n * n / 50 + 1;   /* need e >= rq */
        uint32_t S = (m == 0) ? 0 : ((1u << m) - 1);
        uint32_t limit = (m == 0) ? 0 : (1u << n);
        int best = 1 << 30;
        while (1) {
            int e = 0; uint32_t T = S;
            while (T) { int v = __builtin_ctz(T); T &= T - 1; e += __builtin_popcount(adj[v] & S); }
            e >>= 1;
            if (e < best) { best = e; if (best < rq) break; }
            if (m == 0) break;
            uint32_t c = S & -S; uint32_t q = S + c;
            S = (((q ^ S) >> 2) / c) | q;
            if (S >= limit) break;
        }
        if (best >= rq) {
            hits++;
            printf("COUNTEREXAMPLE n=%d min=%d need>=%lld %s\n", n, best, rq, line);
            fflush(stdout);
        }
    }
    fprintf(stderr, "checked %lld graphs, %lld counterexamples\n", cnt, hits);
    return 0;
}
