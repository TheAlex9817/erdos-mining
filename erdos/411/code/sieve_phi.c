#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <time.h>

int main(int argc, char **argv) {
    if (argc != 3) {
        fprintf(stderr, "usage: %s LIMIT OUTPUT_FILE\n", argv[0]);
        return 2;
    }
    char *end = NULL;
    unsigned long long limit = strtoull(argv[1], &end, 10);
    if (end == argv[1] || *end != '\0' || limit == 0) {
        fprintf(stderr, "invalid LIMIT\n");
        return 2;
    }
    size_t N = (size_t)limit * 2ULL;
    if (N < limit) {
        fprintf(stderr, "limit too large\n");
        return 2;
    }

    clock_t t0 = clock();
    uint32_t *phi = calloc(N + 1, sizeof(uint32_t));
    if (!phi) {
        fprintf(stderr, "out of memory for phi sieve up to %zu\n", N);
        return 1;
    }
    for (size_t i = 0; i <= N; ++i) phi[i] = (uint32_t)i;

    for (size_t p = 2; p <= N; ++p) {
        if (phi[p] == p) {
            for (size_t j = p; j <= N; j += p) {
                phi[j] -= phi[j] / (uint32_t)p;
            }
        }
    }

    clock_t t1 = clock();
    FILE *out = fopen(argv[2], "w");
    if (!out) {
        fprintf(stderr, "cannot open output file\n");
        free(phi);
        return 1;
    }
    unsigned long long count = 0;
    for (unsigned long long m = 1; m <= limit; ++m) {
        unsigned long long pm = phi[m];
        unsigned long long n = m + pm;
        if (n <= N && pm + (unsigned long long)phi[n] == m) {
            fprintf(out, "%llu\n", m);
            ++count;
        }
    }
    fclose(out);
    clock_t t2 = clock();
    fprintf(stderr, "limit=%llu N=%zu solutions=%llu sieve_seconds=%.3f scan_seconds=%.3f total_seconds=%.3f\n",
            limit, N, count,
            (double)(t1 - t0) / CLOCKS_PER_SEC,
            (double)(t2 - t1) / CLOCKS_PER_SEC,
            (double)(t2 - t0) / CLOCKS_PER_SEC);
    free(phi);
    return 0;
}
