/* Independent dense-array census for n = a^4+b^4+c^4+d^4 <= M,
 * 1 <= a <= b <= c <= d.
 *
 * Different algorithm from census4.c: precompute all unordered pairs
 * (a,b) with a<=b, then iterate canonical pair splits (a,b)|(c,d) with
 * b <= c, incrementing a dense byte array cnt[a^4+b^4+c^4+d^4] directly.
 * No sorting, no external memory.
 *
 * Requires M small enough that one byte per n is safe (max unordered
 * count < 255); intended for M = 5*10^8 (max count is 9).
 * Single-threaded, < 1 GB RAM.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

typedef struct {
    int a, b;
    long long s;
} Pair;

int main(int argc, char **argv) {
    if (argc != 3) {
        fprintf(stderr, "usage: %s M out_prefix\n", argv[0]);
        return 2;
    }
    long long M = atoll(argv[1]);
    const char *prefix = argv[2];
    int amax = 1;
    while (1) {
        long long x = (long long)(amax + 1);
        long long x4 = x * x * x * x;
        if (x4 > M) break;
        amax++;
    }
    long long pw[2048];
    for (int a = 1; a <= amax; a++) {
        long long a2 = (long long)a * a;
        pw[a] = a2 * a2;
    }

    size_t maxpairs = (size_t)amax * (size_t)(amax + 1) / 2 + 16;
    Pair *pairs = malloc(maxpairs * sizeof(Pair));
    if (!pairs) { fprintf(stderr, "alloc pairs failed\n"); return 1; }
    size_t np = 0;
    for (int a = 1; a <= amax; a++) {
        for (int b = a; b <= amax; b++) {
            long long s = pw[a] + pw[b];
            if (s > M) break;
            pairs[np].a = a;
            pairs[np].b = b;
            pairs[np].s = s;
            np++;
        }
    }
    fprintf(stderr, "M=%lld amax=%d pairs=%zu\n", M, amax, np);

    unsigned char *cnt = calloc((size_t)M + 1, 1);
    if (!cnt) { fprintf(stderr, "calloc %lld failed\n", M); return 1; }

    /* For each pair p=(a,b), only pairs q=(c,d) with c >= b are allowed
     * (canonical split of a<=b<=c<=d). pairs[] is generated with a
     * ascending, so first index with a >= b is found by a pointer table. */
    int *start_idx = malloc((size_t)(amax + 2) * sizeof(int));
    if (!start_idx) { fprintf(stderr, "alloc start failed\n"); return 1; }
    for (int base = 1; base <= amax + 1; base++) {
        int lo = 0, hi = (int)np;
        while (lo < hi) {
            int mid = (lo + hi) / 2;
            if (pairs[mid].a < base) lo = mid + 1;
            else hi = mid;
        }
        start_idx[base] = lo;
    }

    unsigned long long total = 0, ordered = 0;
    for (size_t i = 0; i < np; i++) {
        int a = pairs[i].a, b = pairs[i].b;
        long long s1 = pairs[i].s;
        if (s1 + 2 > M) continue; /* smallest second pair is 1+1=2 */
        int j0 = start_idx[b];
        for (size_t j = (size_t)j0; j < np; j++) {
            long long s = s1 + pairs[j].s;
            if (s > M) continue;
            unsigned char v = cnt[s];
            if (v == 255) {
                fprintf(stderr, "byte overflow at n=%lld\n", s);
                return 1;
            }
            cnt[s] = (unsigned char)(v + 1);
            total++;
            int c = pairs[j].a, d = pairs[j].b;
            int w;
            if (a == d) w = 1;
            else if (a == c || b == d) w = 4;
            else if (a == b && c == d) w = 6;
            else if (a == b || b == c || c == d) w = 12;
            else w = 24;
            ordered += (unsigned)w;
        }
    }

    unsigned long long hist[256];
    memset(hist, 0, sizeof hist);
    unsigned long long distinct = 0, entries = 0;
    int bestU = 0;
    long long bestN = -1;
    for (long long n = 4; n <= M; n++) {
        unsigned v = cnt[n];
        if (!v) continue;
        distinct++;
        entries += v;
        hist[v]++;
        if ((int)v > bestU) { bestU = (int)v; bestN = n; }
    }
    unsigned long long hsum = 0, weighted = 0;
    for (int u = 1; u < 256; u++) {
        if (hist[u]) { hsum += hist[u]; weighted += (unsigned long long)u * hist[u]; }
    }
    printf("M=%lld amax=%d pairs=%zu quadruples=%llu entries=%llu distinct=%llu ordered=%llu best_unordered=%d best_n=%lld hist_sum=%llu weighted=%llu\n",
           M, amax, np, total, entries, distinct, ordered, bestU, bestN, hsum, weighted);
    printf("HISTOGRAM\n");
    for (int u = 1; u < 256; u++)
        if (hist[u]) printf("HIST %d %llu\n", u, hist[u]);

    char path[1024];
    snprintf(path, sizeof path, "%s_hist.txt", prefix);
    FILE *f = fopen(path, "w");
    if (!f) { perror(path); return 1; }
    for (int u = 1; u < 256; u++)
        if (hist[u]) fprintf(f, "%d %llu\n", u, hist[u]);
    fclose(f);

    free(cnt);
    free(pairs);
    free(start_idx);
    return 0;
}
