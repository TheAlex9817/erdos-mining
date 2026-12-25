/*
 * Exact census of consecutive integers with pairwise distinct divisor counts
 * (OEIS A048892 / Erdos problem #945), up to an integer bound N.
 *
 * Single-threaded segmented tau sieve.  For each segment [lo, hi] it computes
 *   tau(n) = product over primes p of (v_p(n) + 1)
 * without division in the inner loops:
 *   - the exponent of 2 is obtained with __builtin_ctzll;
 *   - for odd primes p, multiples of p^k (k >= 1) update the small-prime
 *     product and the divisor-count factor incrementally;
 *   - a residual prime factor > sqrt(hi) multiplies tau by 2.
 *
 * The streaming scan keeps the longest suffix with pairwise distinct tau
 * values and records the first start a(k) of every new record length k.
 *
 * Usage: census N OUTDIR [SEGMENT_SIZE]
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <time.h>
#include <sys/resource.h>

#define MAXREC 64
#define MAXCP 32

static inline uint32_t upd_tau(uint32_t t, int k) {
    switch (k) {
        case 2: return (t / 2) * 3;
        case 3: return (t / 3) * 4;
        case 4: return (t / 4) * 5;
        case 5: return (t / 5) * 6;
        case 6: return (t / 6) * 7;
        case 7: return (t / 7) * 8;
        case 8: return (t / 8) * 9;
        case 9: return (t / 9) * 10;
        case 10: return (t / 10) * 11;
        default: return (t / (uint32_t)k) * (uint32_t)(k + 1);
    }
}

int main(int argc, char **argv) {
    if (argc < 3) {
        fprintf(stderr, "usage: %s N OUTDIR [SEGMENT_SIZE]\n", argv[0]);
        return 2;
    }
    uint64_t N = strtoull(argv[1], NULL, 10);
    const char *outdir = argv[2];
    uint32_t S = (argc > 3) ? (uint32_t)strtoul(argv[3], NULL, 10) : 131072u;
    if (S < 1024) S = 1024;

    uint64_t lim = (uint64_t)sqrt((long double)N) + 2;
    uint8_t *sieve = calloc(lim / 2 + 2, 1);
    if (!sieve) { fprintf(stderr, "alloc sieve failed\n"); return 1; }
    uint64_t npr = 0;
    for (uint64_t i = 3; i <= lim; i += 2) {
        if (!sieve[i >> 1]) {
            npr++;
            if (i * i <= lim) {
                for (uint64_t j = i * i; j <= lim; j += 2 * i) sieve[j >> 1] = 1;
            }
        }
    }
    uint32_t *primes = malloc((size_t)(npr + 1) * sizeof(uint32_t));
    if (!primes) { fprintf(stderr, "alloc primes failed\n"); return 1; }
    size_t pi = 0;
    for (uint64_t i = 3; i <= lim; i += 2) {
        if (!sieve[i >> 1]) primes[pi++] = (uint32_t)i;
    }
    free(sieve);

    uint64_t *prod = malloc((size_t)S * sizeof(uint64_t));
    uint16_t *tau = malloc((size_t)S * sizeof(uint16_t));
    if (!prod || !tau) { fprintf(stderr, "alloc segment failed\n"); return 1; }

    /* last_seen[value] is the last position carrying that tau value */
    uint64_t last_seen[65536];
    memset(last_seen, 0, sizeof(last_seen));

    uint16_t hist[128];
    memset(hist, 0, sizeof(hist));

    uint64_t rec_start[MAXREC], rec_end[MAXREC];
    uint16_t rec_tau[MAXREC][MAXREC];
    memset(rec_tau, 0, sizeof(rec_tau));
    for (int i = 0; i < MAXREC; i++) { rec_start[i] = 0; rec_end[i] = 0; }
    uint32_t max_run = 0;
    uint64_t max_start = 0;

    /* counts of length-k windows (k = 10..20) fully inside [1, N] */
    unsigned long long cnt[21];
    uint64_t first_start[21], last_start[21];
    for (int k = 0; k <= 20; k++) { cnt[k] = 0; first_start[k] = 0; last_start[k] = 0; }

    uint64_t cps[MAXCP];
    int ncp = 0;
    uint64_t cand[] = {1000000ULL, 10000000ULL, 20000000ULL, 100000000ULL,
                       1000000000ULL, 2000000000ULL, 10000000000ULL,
                       20000000000ULL, 30000000000ULL, 31300000000ULL};
    for (size_t i = 0; i < sizeof(cand) / sizeof(cand[0]); i++) {
        if (cand[i] <= N) cps[ncp++] = cand[i];
    }
    if (ncp == 0 || cps[ncp - 1] != N) cps[ncp++] = N;

    uint64_t left = 1;
    int cp_idx = 0;
    unsigned long long cp_count[MAXCP][21];
    uint32_t cp_max_run[MAXCP];
    uint64_t cp_max_start[MAXCP];
    for (int i = 0; i < ncp; i++) {
        cp_max_run[i] = 0; cp_max_start[i] = 0;
        for (int k = 0; k <= 20; k++) cp_count[i][k] = 0;
    }

    struct timespec t0, t1;
    clock_gettime(CLOCK_MONOTONIC, &t0);

    for (uint64_t lo = 1; lo <= N; lo += (uint64_t)S) {
        uint32_t len = (uint32_t)((N - lo + 1 < (uint64_t)S) ? (N - lo + 1) : (uint64_t)S);
        uint64_t hib = lo + len - 1;

        for (uint32_t i = 0; i < len; i++) {
            uint64_t n = lo + i;
            int v = __builtin_ctzll(n);
            tau[i] = (uint16_t)(v + 1);
            prod[i] = 1;
        }

        for (size_t ii = 0; ii < pi; ii++) {
            uint64_t p = primes[ii];
            if (p * p > hib) break;
            uint64_t first = ((lo + p - 1) / p) * p;
            for (uint64_t v = first; v <= hib; v += p) {
                uint32_t idx = (uint32_t)(v - lo);
                prod[idx] *= p;
                tau[idx] = (uint16_t)(tau[idx] << 1);
            }
            if (p > hib / p) continue;
            uint64_t pk = p * p;
            int k = 2;
            while (pk <= hib) {
                first = ((lo + pk - 1) / pk) * pk;
                for (uint64_t v = first; v <= hib; v += pk) {
                    uint32_t idx = (uint32_t)(v - lo);
                    prod[idx] *= p;
                    tau[idx] = (uint16_t)upd_tau(tau[idx], k);
                }
                if (pk > hib / p) break;
                pk *= p;
                k++;
            }
        }

        for (uint32_t i = 0; i < len; i++) {
            uint64_t n = lo + i;
            int v = __builtin_ctzll(n);
            uint64_t oddpart = n >> v;
            uint32_t tv = tau[i];
            if (prod[i] < oddpart) {
                tv <<= 1;
            } else if (prod[i] > oddpart) {
                fprintf(stderr, "internal error: prod > oddpart at %llu\n",
                        (unsigned long long)n);
                return 1;
            }
            if (tv >= 65536) {
                fprintf(stderr, "internal error: tau overflow at %llu\n",
                        (unsigned long long)n);
                return 1;
            }
            hist[n & 127] = (uint16_t)tv;

            uint64_t prev = last_seen[tv];
            if (prev + 1 > left) left = prev + 1;
            last_seen[tv] = n;
            uint32_t run = (uint32_t)(n - left + 1);

            if (run >= 10) {
                uint32_t upto = run < 20 ? run : 20;
                for (uint32_t k = 10; k <= upto; k++) {
                    uint64_t ws = n - k + 1;
                    cnt[k]++;
                    if (first_start[k] == 0) first_start[k] = ws;
                    last_start[k] = ws;
                }
            }

            if (run > max_run) {
                if (run >= MAXREC) {
                    fprintf(stderr, "record length exceeds MAXREC\n");
                    return 1;
                }
                max_run = run;
                max_start = left;
                rec_start[run] = left;
                rec_end[run] = n;
                for (uint32_t j = 0; j < run; j++) {
                    rec_tau[run][j] = hist[(left + j) & 127];
                }
            }

            while (cp_idx < ncp && n == cps[cp_idx]) {
                cp_max_run[cp_idx] = max_run;
                cp_max_start[cp_idx] = max_start;
                for (int k = 0; k <= 20; k++) cp_count[cp_idx][k] = cnt[k];
                cp_idx++;
            }
        }
    }

    clock_gettime(CLOCK_MONOTONIC, &t1);
    double dt = (t1.tv_sec - t0.tv_sec) + (t1.tv_nsec - t0.tv_nsec) / 1e9;
    struct rusage ru;
    getrusage(RUSAGE_SELF, &ru);
    long maxrss_kb = ru.ru_maxrss;

    char path[4096];
    snprintf(path, sizeof(path), "%s/a048892_records.tsv", outdir);
    FILE *f = fopen(path, "w");
    if (!f) { perror("open records"); return 1; }
    fprintf(f, "k\tstart\tend\ttau_vector\n");
    for (uint32_t k = 1; k <= max_run; k++) {
        fprintf(f, "%u\t%llu\t%llu\t", k,
                (unsigned long long)rec_start[k], (unsigned long long)rec_end[k]);
        for (uint32_t j = 0; j < k; j++) {
            if (j) fputc(',', f);
            fprintf(f, "%u", (unsigned)rec_tau[k][j]);
        }
        fputc('\n', f);
    }
    fclose(f);

    snprintf(path, sizeof(path), "%s/step_function.tsv", outdir);
    f = fopen(path, "w");
    if (!f) { perror("open step"); return 1; }
    fprintf(f, "F\tx_from\tx_to\n");
    for (uint32_t k = 1; k <= max_run; k++) {
        uint64_t from = (k == 1) ? 1 : rec_end[k];
        uint64_t to = (k < max_run) ? rec_end[k + 1] - 1 : N;
        fprintf(f, "%u\t%llu\t%llu\n", k,
                (unsigned long long)from, (unsigned long long)to);
    }
    fclose(f);

    snprintf(path, sizeof(path), "%s/checkpoints.tsv", outdir);
    f = fopen(path, "w");
    if (!f) { perror("open checkpoints"); return 1; }
    fprintf(f, "checkpoint\tmax_run\tmax_run_start\tcount10\tcount11\tcount12\tcount13\tcount14\tcount15\n");
    for (int i = 0; i < ncp; i++) {
        fprintf(f, "%llu\t%u\t%llu", (unsigned long long)cps[i],
                cp_max_run[i], (unsigned long long)cp_max_start[i]);
        for (int k = 10; k <= 15; k++) fprintf(f, "\t%llu", cp_count[i][k]);
        fputc('\n', f);
    }
    fclose(f);

    snprintf(path, sizeof(path), "%s/run_counts.tsv", outdir);
    f = fopen(path, "w");
    if (!f) { perror("open run_counts"); return 1; }
    fprintf(f, "length\tcount\tfirst_start\tlast_start\n");
    for (int k = 10; k <= 20; k++) {
        fprintf(f, "%d\t%llu\t%llu\t%llu\n", k, cnt[k],
                (unsigned long long)first_start[k],
                (unsigned long long)last_start[k]);
    }
    fclose(f);

    snprintf(path, sizeof(path), "%s/summary.json", outdir);
    f = fopen(path, "w");
    if (!f) { perror("open summary"); return 1; }
    fprintf(f, "{\n");
    fprintf(f, "  \"N\": %llu,\n", (unsigned long long)N);
    fprintf(f, "  \"segment_size\": %u,\n", S);
    fprintf(f, "  \"max_run\": %u,\n", max_run);
    fprintf(f, "  \"max_run_start\": %llu,\n", (unsigned long long)max_start);
    fprintf(f, "  \"max_run_end\": %llu,\n",
            (unsigned long long)(rec_end[max_run]));
    fprintf(f, "  \"a15\": %llu,\n", (unsigned long long)(max_run >= 15 ? rec_start[15] : 0));
    fprintf(f, "  \"elapsed_seconds\": %.3f,\n", dt);
    fprintf(f, "  \"maxrss_kb\": %ld\n", maxrss_kb);
    fprintf(f, "}\n");
    fclose(f);

    printf("N=%llu max_run=%u max_start=%llu max_end=%llu elapsed=%.3f maxrss_kb=%ld\n",
           (unsigned long long)N, max_run, (unsigned long long)max_start,
           (unsigned long long)rec_end[max_run], dt, maxrss_kb);
    return 0;
}
