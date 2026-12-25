/* Exhaustive segmented-squarefree search for Erdős #675 / OEIS A401757.

   Finds every k in [START, START+COUNT-1] such that, for every j=1..J,
       squarefree(j) == squarefree(k+j).

   The segment is marked with p^2 for every prime p <= sqrt(END+J), so the
   squarefree flags are exact. Compile:
       gcc -O3 -march=native -Wall -Wextra -o search_segmented search_segmented.c -lm
   Usage:
       ./search_segmented START COUNT J
*/
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>

static int is_squarefree_small(unsigned n) {
    for (unsigned p = 2; p * p <= n; ++p) {
        if (n % (p * p) == 0) return 0;
    }
    return 1;
}

int main(int argc, char **argv) {
    if (argc != 4) {
        fprintf(stderr, "usage: %s START COUNT J\n", argv[0]);
        return 2;
    }
    uint64_t start = strtoull(argv[1], NULL, 10);
    uint64_t count = strtoull(argv[2], NULL, 10);
    uint64_t J64 = strtoull(argv[3], NULL, 10);
    if (start < 1 || count < 1 || J64 < 1 || J64 > 100000 ||
        start > UINT64_MAX - count - J64) {
        fprintf(stderr, "invalid range or J\n");
        return 2;
    }
    const int J = (int)J64;
    const uint64_t endk = start + count - 1;

    uint8_t *pat = malloc((size_t)J + 1);
    if (!pat) return 1;
    for (int j = 1; j <= J; ++j) pat[j] = (uint8_t)is_squarefree_small((unsigned)j);

    const uint64_t hi = endk + (uint64_t)J;
    uint32_t bound = (uint32_t)sqrtl((long double)hi) + 2;
    uint8_t *comp = calloc((size_t)bound + 1, 1);
    uint32_t *primes = malloc(((size_t)bound + 1) * sizeof(uint32_t));
    if (!comp || !primes) return 1;
    uint32_t pc = 0;
    for (uint32_t i = 2; i <= bound; ++i) {
        if (!comp[i]) {
            primes[pc++] = i;
            if ((uint64_t)i * i <= bound) {
                for (uint64_t m = (uint64_t)i * i; m <= bound; m += i) comp[m] = 1;
            }
        }
    }
    free(comp);

    const uint64_t BLOCK = 1u << 20;
    uint8_t *sf = malloc((size_t)BLOCK + (size_t)J + 16);
    if (!sf) return 1;
    uint64_t found_count = 0;
    uint64_t first_found = 0;

    for (uint64_t bs = start; bs <= endk; bs += BLOCK) {
        uint64_t be = bs + BLOCK - 1;
        if (be > endk) be = endk;
        uint64_t lo = bs + 1;
        uint64_t hh = be + (uint64_t)J;
        size_t len = (size_t)(hh - lo + 1);
        memset(sf, 1, len);
        for (uint32_t pi = 0; pi < pc; ++pi) {
            uint64_t p = primes[pi];
            uint64_t p2 = p * p;
            uint64_t first = (lo + p2 - 1) / p2 * p2;
            for (uint64_t m = first; m <= hh; m += p2) sf[m - lo] = 0;
        }
        for (uint64_t k = bs; k <= be; ++k) {
            int ok = 1;
            size_t base = (size_t)(k + 1 - lo);
            for (int j = 1; j <= J; ++j) {
                if (sf[base + (size_t)(j - 1)] != pat[j]) { ok = 0; break; }
            }
            if (ok) {
                if (!found_count) first_found = k;
                ++found_count;
                printf("FOUND %llu\n", (unsigned long long)k);
            }
        }
    }
    printf("range %llu..%llu count=%llu J=%d found=%llu first=%llu\n",
           (unsigned long long)start, (unsigned long long)endk,
           (unsigned long long)count, J,
           (unsigned long long)found_count,
           (unsigned long long)first_found);
    free(sf);
    free(primes);
    free(pat);
    return 0;
}
