/* Stanley sequence S(0,4) (OEIS A005487) greedy generator.
   Definition: a_0=0, a_1=4; a_{k+1} least integer > a_k with no 3-term AP.
   O(N^2) pair-marking, bitset forbidden. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>

static long long *terms;
static unsigned long long *fbits;
static long long cap_bits = 0;
static long long nterms = 0;
static long long target = 0;

static void grow_bits(long long need) {
    if (need < cap_bits) return;
    long long newcap = cap_bits ? cap_bits : (1LL<<28);
    while (newcap <= need) newcap *= 2;
    size_t oldwords = (cap_bits + 63) / 64;
    size_t newwords = (newcap + 63) / 64;
    fbits = realloc(fbits, newwords * sizeof(unsigned long long));
    if (!fbits) { perror("realloc"); exit(1); }
    memset(fbits + oldwords, 0, (newwords - oldwords) * sizeof(unsigned long long));
    cap_bits = newcap;
}

static inline void setbit(long long x) {
    fbits[x >> 6] |= 1ULL << (x & 63);
}
static inline int testbit(long long x) {
    return (fbits[x >> 6] >> (x & 63)) & 1ULL;
}

static void add_term(long long t) {
    /* mark y = 2*t - s for each existing s < t */
    for (long long i = 0; i < nterms; i++) {
        long long s = terms[i];
        long long y = 2LL * t - s;
        if (y <= t) continue;
        if (y >= cap_bits) grow_bits(y + 1);
        setbit(y);
    }
    terms[nterms++] = t;
}

int main(int argc, char **argv) {
    if (argc < 3) {
        fprintf(stderr, "usage: %s N out.txt\n", argv[0]);
        return 1;
    }
    target = atoll(argv[1]);
    const char *outpath = argv[2];
    terms = malloc((target + 2) * sizeof(long long));
    if (!terms) { perror("malloc"); return 1; }
    grow_bits(1LL<<28);

    /* seed */
    add_term(0);
    add_term(4);

    long long cand = 5;
    struct timespec t0, t1;
    clock_gettime(CLOCK_MONOTONIC, &t0);
    long long last_report = 0;
    while (nterms < target + 1) { /* nterms counts; want target+1 terms (0..target) */
        if (cand >= cap_bits) grow_bits(cand + 1);
        if (!testbit(cand)) {
            add_term(cand);
            if (nterms % 5000 == 0 || nterms == target+1) {
                clock_gettime(CLOCK_MONOTONIC, &t1);
                double dt = (t1.tv_sec - t0.tv_sec) + (t1.tv_nsec - t0.tv_nsec)/1e9;
                fprintf(stderr, "terms=%lld last=%lld cap=%lld t=%.1fs\n", nterms, terms[nterms-1], cap_bits, dt);
                fflush(stderr);
            }
        }
        cand++;
    }
    clock_gettime(CLOCK_MONOTONIC, &t1);
    double dt = (t1.tv_sec - t0.tv_sec) + (t1.tv_nsec - t0.tv_nsec)/1e9;
    fprintf(stderr, "DONE terms=%lld last=%lld time=%.1fs\n", nterms, terms[nterms-1], dt);

    FILE *f = fopen(outpath, "w");
    if (!f) { perror("fopen"); return 1; }
    for (long long i = 0; i < nterms; i++) {
        fprintf(f, "%lld %lld\n", i, terms[i]);
    }
    fclose(f);
    /* binary le64 */
    char binpath[4096];
    snprintf(binpath, sizeof(binpath), "%s.bin", outpath);
    FILE *fb = fopen(binpath, "wb");
    for (long long i = 0; i < nterms; i++) {
        unsigned long long v = (unsigned long long)terms[i];
        fwrite(&v, 8, 1, fb);
    }
    fclose(fb);
    return 0;
}