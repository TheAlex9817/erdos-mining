/*
 * census1055.c
 *
 * Exact census of Erdős-Selfridge prime classes (Erdős problem #1055)
 * for all primes p <= N (N up to 10^10).
 *
 * Definition.  A prime p is in class 1 if every prime divisor of p+1 is
 * 2 or 3.  Otherwise
 *     class(p) = 1 + max { class(q) : q prime, q | p+1 }.
 *
 * Method.  Odd numbers are processed in segments.  A segmented sieve marks
 * primes p; simultaneously p+1 is factored by a second segmented pass over
 * primes q <= sqrt(N+1): for each q all positions with q | p+1 are visited,
 * q is divided out of p+1, and the maximum class of the factors is kept.
 * The remaining cofactor is 1 or a prime < p.  Classes of primes up to N/2
 * are kept in a 4-bit-per-odd-number table; classes are computed in
 * increasing order, so every needed factor class is already stored.
 *
 * Single-threaded, memory O(N/8) bytes for the class table (1.25 GB for
 * N = 10^10) plus O(block) scratch.
 */

#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>

#define MAX_CLASS 31

static uint64_t now_ms(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (uint64_t)ts.tv_sec * 1000ULL + (uint64_t)ts.tv_nsec / 1000000ULL;
}

static inline void set_class(uint8_t *arr, uint64_t idx, uint8_t c) {
    uint8_t *p = arr + (idx >> 1);
    if (idx & 1) *p = (uint8_t)((*p & 0x0F) | (c << 4));
    else         *p = (uint8_t)((*p & 0xF0) | c);
}

static inline uint8_t get_class(const uint8_t *arr, uint64_t idx) {
    uint8_t b = arr[idx >> 1];
    return (idx & 1) ? (uint8_t)(b >> 4) : (uint8_t)(b & 0x0F);
}

/* Simple sieve of Eratosthenes for small limit. */
static uint8_t *small_sieve(uint64_t limit) {
    uint8_t *is_comp = calloc((size_t)limit + 1, 1);
    if (!is_comp) { fprintf(stderr, "alloc small sieve failed\n"); exit(1); }
    for (uint64_t i = 2; i * i <= limit; i++) {
        if (!is_comp[i]) {
            for (uint64_t j = i * i; j <= limit; j += i) is_comp[j] = 1;
        }
    }
    return is_comp;
}

/* Compute classes of all primes <= limit using SPF, independently of the
 * main segmented routine.  Return array cls[limit+1] (0 for non-prime). */
static uint8_t *small_classes(uint64_t limit, const uint8_t *is_comp) {
    uint8_t *cls = calloc((size_t)limit + 1, 1);
    if (!cls) { fprintf(stderr, "alloc small classes failed\n"); exit(1); }

    uint64_t spf_limit = limit + 1;
    uint32_t *spf = calloc((size_t)spf_limit + 1, sizeof(uint32_t));
    if (!spf) { fprintf(stderr, "alloc spf failed\n"); exit(1); }
    for (uint64_t i = 2; i <= spf_limit; i++) {
        if (spf[i] == 0) {
            spf[i] = (uint32_t)i;
            if (i * i <= spf_limit) {
                for (uint64_t j = i * i; j <= spf_limit; j += i)
                    if (spf[j] == 0) spf[j] = (uint32_t)i;
            }
        }
    }

    for (uint64_t p = 2; p <= limit; p++) {
        if (is_comp[p]) continue;
        if (p == 2) { cls[p] = 1; continue; }
        uint64_t m = p + 1;
        int smooth = 1;
        uint8_t maxc = 0;
        while (m > 1) {
            uint32_t f = spf[m];
            while (m % f == 0) m /= f;
            uint8_t cf;
            if (f == 2 || f == 3) cf = 1;
            else {
                if (f > p) {
                    fprintf(stderr, "internal: small factor %u > prime %llu\n",
                            f, (unsigned long long)p);
                    exit(1);
                }
                cf = cls[f];
                if (cf == 0) {
                    fprintf(stderr, "internal: unknown class for %u\n", f);
                    exit(1);
                }
            }
            if (f > 3) smooth = 0;
            if (cf > maxc) maxc = cf;
        }
        cls[p] = (uint8_t)(smooth ? 1 : 1 + maxc);
    }
    free(spf);
    return cls;
}

static void usage(const char *prog) {
    fprintf(stderr, "usage: %s N [block_shift=19] [high_min=99]\n", prog);
}

int main(int argc, char **argv) {
    if (argc < 2) { usage(argv[0]); return 1; }
    uint64_t N = strtoull(argv[1], NULL, 10);
    int block_shift = (argc >= 3) ? atoi(argv[2]) : 19;
    int high_min = (argc >= 4) ? atoi(argv[3]) : 99;
    if (block_shift < 10 || block_shift > 26) {
        fprintf(stderr, "bad block_shift\n");
        return 1;
    }
    if (N < 10) { fprintf(stderr, "N too small\n"); return 1; }

    uint64_t t0 = now_ms();

    /* QMAX: all primes <= sqrt(N+1) are used to factor p+1 for p <= N. */
    uint64_t qmax = (uint64_t)sqrtl((long double)N + 1.0L);
    while ((qmax + 1) * (qmax + 1) <= N + 1) qmax++;
    while (qmax * qmax > N + 1) qmax--;
    if (qmax < 2) qmax = 2;

    uint8_t *is_comp_small = small_sieve(qmax);
    uint8_t *cls_small = small_classes(qmax, is_comp_small);

    /* List of odd primes <= qmax. */
    size_t nsp = 0;
    for (uint64_t q = 3; q <= qmax; q += 2)
        if (!is_comp_small[q]) nsp++;
    uint32_t *sp = malloc(nsp * sizeof(uint32_t));
    uint32_t *inv2 = malloc(nsp * sizeof(uint32_t));
    if (!sp || !inv2) { fprintf(stderr, "alloc small primes failed\n"); return 1; }
    size_t k = 0;
    for (uint64_t q = 3; q <= qmax; q += 2) {
        if (!is_comp_small[q]) {
            sp[k] = (uint32_t)q;
            inv2[k] = (uint32_t)((q + 1) / 2);
            k++;
        }
    }
    fprintf(stderr, "[init] N=%llu qmax=%llu odd_small_primes=%zu (%.3f s)\n",
            (unsigned long long)N, (unsigned long long)qmax, nsp,
            (now_ms() - t0) / 1000.0);

    /* Class table for primes <= M = floor(N/2), packed nibbles indexed by
     * (p-1)/2 for odd p.  Number of odd indices up to M is (M+1)/2. */
    uint64_t M = N / 2;
    uint64_t num_idx = (M + 1) / 2;
    uint64_t nbytes = (num_idx + 1) / 2;
    uint8_t *class_arr = calloc((size_t)nbytes, 1);
    if (!class_arr) {
        fprintf(stderr, "alloc class array (%llu bytes) failed\n",
                (unsigned long long)nbytes);
        return 1;
    }

    uint64_t B = 1ULL << block_shift;
    uint64_t *comp = calloc((size_t)((B + 63) / 64), sizeof(uint64_t));
    uint64_t *rem = malloc((size_t)B * sizeof(uint64_t));
    uint8_t *maxc = malloc((size_t)B);
    if (!comp || !rem || !maxc) { fprintf(stderr, "alloc block failed\n"); return 1; }

    /* Checkpoints (powers of ten <= N). */
    uint64_t cp_values[12];
    int ncp = 0;
    uint64_t cp = 1000000ULL;
    while (cp <= N && ncp < 12) { cp_values[ncp++] = cp; cp *= 10ULL; }
    int next_cp = 0;

    uint64_t counts[16] = {0};
    uint64_t first[16] = {0};
    int max_class_seen = 0;

    /* p = 2 handled directly. */
    counts[1]++;
    first[1] = 2;
    max_class_seen = 1;

    uint64_t lo = 3;
    uint64_t total_prime_positions = 0;
    uint64_t blocks = 0;
    uint64_t t_main = now_ms();

    while (lo <= N) {
        uint64_t curB = B;
        uint64_t max_i = (N - lo) / 2; /* p = lo + 2*i <= N */
        if (max_i + 1 < curB) curB = max_i + 1;
        uint64_t hi = lo + 2 * (curB - 1);
        uint64_t nwords = (curB + 63) / 64;
        memset(comp, 0, nwords * sizeof(uint64_t));

        /* 1. Segmented primality sieve on odd p in [lo, hi]. */
        for (size_t si = 0; si < nsp; si++) {
            uint64_t r = sp[si];
            if (r * r > hi) break;
            uint64_t start_val;
            if (r * r > lo) {
                start_val = r * r;
            } else {
                uint64_t kq = (lo + r - 1) / r;
                if ((kq & 1) == 0) kq++;
                start_val = kq * r;
            }
            if (start_val > hi) continue;
            uint64_t i0 = (start_val - lo) >> 1;
            for (uint64_t i = i0; i < curB; i += r)
                comp[i >> 6] |= 1ULL << (i & 63);
        }

        /* 2. Initialize rem = odd part of p+1 and maxc = 1 for prime positions. */
        for (uint64_t wi = 0; wi < nwords; wi++) {
            uint64_t w = comp[wi];
            uint64_t base = wi << 6;
            uint64_t nbits = curB - base;
            if (nbits > 64) nbits = 64;
            uint64_t mask = (nbits == 64) ? ~0ULL : ((1ULL << nbits) - 1);
            uint64_t zeros = ~w & mask;
            while (zeros) {
                int bit = __builtin_ctzll(zeros);
                zeros &= zeros - 1;
                uint64_t i = base + (uint64_t)bit;
                uint64_t p = lo + 2 * i;
                uint64_t m = p + 1;
                int tz = __builtin_ctzll(m);
                rem[i] = m >> tz;
                maxc[i] = 1; /* factor 2 has class 1 */
                total_prime_positions++;
            }
        }

        /* 3. Factor p+1 by sieving each odd prime q <= qmax over positions
         *    p == -1 (mod q), only at prime positions. */
        for (size_t si = 0; si < nsp; si++) {
            uint64_t q = sp[si];
            uint64_t rhs = (q - ((lo + 1) % q)) % q;
            uint64_t i0 = (rhs * inv2[si]) % q;
            if (i0 >= curB) continue;
            uint8_t cq = cls_small[q];
            int ge5 = (q >= 5);
            for (uint64_t i = i0; i < curB; i += q) {
                if ((comp[i >> 6] & (1ULL << (i & 63))) == 0) {
                    uint64_t v = rem[i];
                    /* q divides p+1; previous distinct primes were divided out */
                    do { v /= q; } while (v % q == 0);
                    rem[i] = v;
                    uint8_t mc = maxc[i];
                    if (ge5) mc |= 0x80;
                    if ((mc & 0x7F) < cq) mc = (uint8_t)((mc & 0x80) | cq);
                    maxc[i] = mc;
                }
            }
        }

        /* 4. Compute classes in increasing order of p and update outputs. */
        for (uint64_t wi = 0; wi < nwords; wi++) {
            uint64_t w = comp[wi];
            uint64_t base = wi << 6;
            uint64_t nbits = curB - base;
            if (nbits > 64) nbits = 64;
            uint64_t mask = (nbits == 64) ? ~0ULL : ((1ULL << nbits) - 1);
            uint64_t zeros = ~w & mask;
            while (zeros) {
                int bit = __builtin_ctzll(zeros);
                zeros &= zeros - 1;
                uint64_t i = base + (uint64_t)bit;
                uint64_t p = lo + 2 * i;

                while (next_cp < ncp && p > cp_values[next_cp]) {
                    printf("CHECKPOINT %llu",
                           (unsigned long long)cp_values[next_cp]);
                    for (int c = 1; c <= 15; c++)
                        printf(" %llu", (unsigned long long)counts[c]);
                    printf("\n");
                    fflush(stdout);
                    next_cp++;
                }

                uint8_t mc = maxc[i];
                uint64_t v = rem[i];
                if (v > 1) {
                    mc |= 0x80;
                    uint64_t idx = (v - 1) >> 1;
                    if (idx >= num_idx) {
                        fprintf(stderr, "internal: residual %llu outside table (p=%llu)\n",
                                (unsigned long long)v, (unsigned long long)p);
                        return 2;
                    }
                    uint8_t cr = get_class(class_arr, idx);
                    if (cr == 0) {
                        fprintf(stderr, "internal: class(%llu) not yet set (p=%llu)\n",
                                (unsigned long long)v, (unsigned long long)p);
                        return 2;
                    }
                    if ((mc & 0x7F) < cr) mc = (uint8_t)(0x80 | cr);
                }
                uint8_t cls = (mc & 0x80) ? (uint8_t)(1 + (mc & 0x7F)) : 1;
                if (cls > 15) {
                    fprintf(stderr, "class %u exceeds nibble (p=%llu)\n",
                            cls, (unsigned long long)p);
                    return 2;
                }
                counts[cls]++;
                if (first[cls] == 0) first[cls] = p;
                if (cls > max_class_seen) max_class_seen = cls;
                if (cls >= high_min) {
                    printf("HIGH %llu %u\n", (unsigned long long)p, (unsigned)cls);
                }
                if (p <= M) {
                    set_class(class_arr, (p - 1) >> 1, cls);
                }
            }
        }

        blocks++;
        if ((blocks & 255) == 0) {
            fprintf(stderr, "[block %llu] lo=%llu hi=%llu elapsed=%.1f s\n",
                    (unsigned long long)blocks,
                    (unsigned long long)lo, (unsigned long long)hi,
                    (now_ms() - t_main) / 1000.0);
        }
        lo = hi + 2;
    }

    while (next_cp < ncp) {
        printf("CHECKPOINT %llu",
               (unsigned long long)cp_values[next_cp]);
        for (int c = 1; c <= 15; c++)
            printf(" %llu", (unsigned long long)counts[c]);
        printf("\n");
        next_cp++;
    }

    uint64_t total = 0;
    for (int c = 1; c <= 15; c++) total += counts[c];
    printf("N %llu\n", (unsigned long long)N);
    printf("TOTAL %llu\n", (unsigned long long)total);
    printf("MAXCLASS %d\n", max_class_seen);
    for (int c = 1; c <= 15; c++) {
        printf("CLASS %d %llu %llu\n", c,
               (unsigned long long)counts[c],
               (unsigned long long)first[c]);
    }
    fprintf(stderr, "[done] blocks=%llu primes=%llu elapsed=%.3f s\n",
            (unsigned long long)blocks,
            (unsigned long long)total,
            (now_ms() - t0) / 1000.0);

    free(class_arr);
    free(comp);
    free(rem);
    free(maxc);
    free(sp);
    free(inv2);
    free(cls_small);
    free(is_comp_small);
    return 0;
}
