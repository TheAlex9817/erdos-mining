/* Erdős problem #932 census: primes p = p_r with at least two integers n in
 * (p, q), q = next prime after p, such that every prime factor of n is < q-p.
 *
 * Single-threaded segmented sieve with exact verification of every witness.
 * For each segment we compute for every n:
 *   - primality via odd-only segmented Eratosthenes;
 *   - ls = sum_{prime r < 1024} v_r(n) * round(64 log2 r), scaled log2 of the
 *     1024-smooth part of n; mp = largest prime r < 1024 dividing n.
 * A number is 1024-smooth iff ls >= floor(64 log2(s1)) - 384, with a very large
 * margin (the next prime after 1021 is 1031, whose 64*log2 exceeds 640 units).
 * Every candidate qualifier is then checked by exact division.
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>

typedef uint64_t u64;
typedef uint16_t u16;
typedef uint8_t u8;

#define SM 1024
#define MAXPEND 4096

static int P[200000];
static int np;
static int wsc[200];
static int npSM;
static int code_of[SM];

static int exact_smooth_below(u64 n, u64 g) {
    for (int i = 0; i < np && (u64)P[i] < g; i++) {
        int p = P[i];
        if (n % (u64)p == 0) {
            do { n /= (u64)p; } while (n % (u64)p == 0);
            if (n == 1) return 1;
        }
    }
    return n == 1;
}

int main(int argc, char **argv) {
    if (argc < 4) {
        fprintf(stderr, "usage: %s LO HI OUT [BLOCK] [STEP]\n", argv[0]);
        return 1;
    }
    u64 LO = strtoull(argv[1], 0, 10);
    u64 HI = strtoull(argv[2], 0, 10);
    const char *outname = argv[3];
    u64 L = (argc >= 5 && argv[4][0]) ? strtoull(argv[4], 0, 10) : (1ULL << 23);
    u64 report_step = (argc >= 6 && argv[5][0]) ? strtoull(argv[5], 0, 10) : 0;
    if (L < 1024) { fprintf(stderr, "block too small\n"); return 1; }

    u64 start = LO == 0 ? 2 : (LO > 8192 ? LO - 8192 : 2);
    start &= ~1ULL;
    if (start < 2) start = 2;
    u64 internal_end = HI + 4096; /* max gap asserted < SM = 1024 */
    if (internal_end < HI) { fprintf(stderr, "overflow\n"); return 1; }
    u64 R = (u64)sqrtl((long double)internal_end) + 1024;
    /* simple sieve of base primes up to R */
    u8 *base_comp = calloc(R + 1, 1);
    if (!base_comp) { fprintf(stderr, "oom base\n"); return 1; }
    for (u64 i = 2; i * i <= R; i++)
        if (!base_comp[i])
            for (u64 j = i * i; j <= R; j += i) base_comp[j] = 1;
    np = 0;
    for (u64 i = 2; i <= R; i++)
        if (!base_comp[i]) {
            if (np < (int)(sizeof(P)/sizeof(P[0]))) P[np++] = (int)i;
        }
    free(base_comp);
    memset(code_of, 0, sizeof(code_of));
    for (int i = 0; i < np && P[i] < SM; i++) {
        code_of[P[i]] = i + 1;
        wsc[i] = (int)lround(4.0 * log2((double)P[i]));
    }
    npSM = 0;
    while (npSM < np && P[npSM] < SM) npSM++;
    if (P[npSM - 1] < 1021) { fprintf(stderr, "base primes too small\n"); return 1; }

    u16 *cell = malloc((size_t)L * sizeof(u16));
    u8 *comp = malloc((size_t)(L / 2 + 2));
    if (!cell || !comp) { fprintf(stderr, "oom arrays\n"); return 1; }

    FILE *fo = fopen(outname, "w");
    if (!fo) { perror("fopen out"); return 1; }

    u64 last_prime = 0;
    int have_last = 0;
    u64 *pend_n = malloc(sizeof(u64) * MAXPEND);
    u8 *pend_c = malloc(MAXPEND);
    int npend = 0;
    if (!pend_n || !pend_c) { fprintf(stderr, "oom pend\n"); return 1; }

    long long total_good = 0, primes_in_range = 0;
    int maxgap = 0; u64 maxgap_p = 0;
    int maxqual = 0; u64 maxqual_p = 0;
    int stop = 0;

    /* checkpoints: every report_step boundary in [LO, HI], plus HI */
    u64 cp_next = 0;
    if (report_step > 0) {
        cp_next = LO == 0 ? report_step : ((LO / report_step) + 1) * report_step;
        if (cp_next <= LO) cp_next += report_step;
    }
    int cp_hi_done = 0;

    u64 pos = start;
    while (pos < internal_end && !stop) {
        int exact_mode = (pos < 1000000);
        u64 s0 = pos;
        u64 s1;
        if (exact_mode) {
            u64 cap = 1000000;
            if (cap > internal_end) cap = internal_end;
            s1 = s0 + 1000000;
            if (s1 > cap) s1 = cap;
            if (s1 > s0 + L) s1 = s0 + L;
        } else {
            s1 = s0 + L;
            if (s1 > internal_end) s1 = internal_end;
            if (s1 > s0 * 4 && s0 <= (1ULL<<60)) s1 = s0 * 4;
        }
        /* keep s0 even; it always is because start even and increments are even or cap even */
        size_t len = (size_t)(s1 - s0);
        if (len == 0) { pos = s1; continue; }

        int64_t T;
        if (exact_mode) {
            /* exact 1024-smooth classification for small n (s0 < 10^6) */
            for (size_t idx = 0; idx < len; idx++) {
                u64 n = s0 + idx;
                if (n < 2) { cell[idx] = 0; continue; }
                u64 m = n; int code = 0; int smooth = 1;
                for (int i = 0; i < npSM; i++) {
                    u64 p = (u64)P[i];
                    if (p * p > m) break;
                    while (m % p == 0) { m /= p; code = i + 1; }
                }
                if (m == 1) {
                    /* fully factored by small primes */
                } else if (m < SM && code_of[m] > 0) {
                    code = code_of[m];
                } else {
                    smooth = 0;
                }
                cell[idx] = smooth ? (u16)(((unsigned)code << 8) | 1u) : 0;
            }
            T = 1;
            /* prime composites for exact segments too */
            memset(comp, 0, (len + 1) / 2 + 1);
            for (int i = 1; i < np; i++) {
                u64 p = (u64)P[i];
                u64 ps = p * p;
                if (ps >= s1) break;
                u64 st = ((s0 + p - 1) / p) * p;
                if (st < ps) st = ps;
                if ((st & 1) == 0) st += p;
                for (u64 j = st; j < s1; j += 2 * p) comp[(j - s0) >> 1] = 1;
            }
        } else {
            memset(cell, 0, len * sizeof(u16));
            memset(comp, 0, (len + 1) / 2 + 1);
            for (int i = 1; i < np; i++) {
                u64 p = (u64)P[i];
                u64 ps = p * p;
                if (ps >= s1) break;
                u64 st = ((s0 + p - 1) / p) * p;
                if (st < ps) st = ps;
                if ((st & 1) == 0) st += p;
                for (u64 j = st; j < s1; j += 2 * p) comp[(j - s0) >> 1] = 1;
            }
            /* odd primes only; factor 2 accounted for via ctz at scan time */
            for (int i = 1; i < npSM; i++) {
                u64 p = (u64)P[i];
                int w = wsc[i];
                u16 ch = (u16)((unsigned)(i + 1) << 8);
                for (u64 pe = p; pe < s1; ) {
                    u64 st = ((s0 + pe - 1) / pe) * pe;
                    for (u64 j = st; j < s1; j += pe) {
                        size_t off = (size_t)(j - s0);
                        u16 v = cell[off];
                        cell[off] = (u16)(((v & 0xFFu) + (unsigned)w) | ch);
                    }
                    if (pe > (s1 - 1) / p) break;
                    pe *= p;
                }
            }
            double lg1 = log2((double)s1);
            T = (int64_t)floor(4.0 * lg1) - 23;
        }

        for (size_t idx = 0; idx < len; idx++) {
            u64 n = s0 + idx;
            int prime = 0;
            if (n == 2) prime = 1;
            else if (n > 2 && (n & 1) && !comp[(n - s0) >> 1]) prime = 1;
            if (prime) {
                if (!have_last) {
                    have_last = 1;
                    last_prime = n;
                    npend = 0;
                    if (n >= LO && n < HI) primes_in_range++;
                    /* checkpoints <= n (unlikely for n=2) */
                    while (report_step > 0 && cp_next <= n && cp_next <= HI) {
                        printf("CHECKPOINT %llu good=%lld primes=%lld\n",
                               (unsigned long long)cp_next, total_good,
                               primes_in_range);
                        cp_next += report_step;
                    }
                } else {
                    u64 p = last_prime;
                    u64 q = n;
                    u64 g = q - p;
                    if (g >= (u64)SM) {
                        fprintf(stderr, "ERROR gap %llu >= %d at p=%llu q=%llu\n",
                                (unsigned long long)g, SM,
                                (unsigned long long)p, (unsigned long long)q);
                        return 3;
                    }
                    if (g > (u64)maxgap && p >= LO && p < HI) {
                        maxgap = (int)g; maxgap_p = p;
                    }
                    int k = 0;
                    for (int t = 0; t < npend; t++) {
                        u8 code = pend_c[t];
                        u64 mpval = (u64)P[code - 1];
                        if (mpval < g && exact_smooth_below(pend_n[t], g)) k++;
                    }
                    if (k >= 2 && p >= LO && p < HI) {
                        total_good++;
                        fprintf(fo, "%llu %llu %d\n",
                                (unsigned long long)p,
                                (unsigned long long)g, k);
                        if (k > maxqual) { maxqual = k; maxqual_p = p; }
                    }
                    /* record checkpoints X with p < X <= q after gap processed */
                    while (report_step > 0 && cp_next <= q && cp_next <= HI) {
                        printf("CHECKPOINT %llu good=%lld primes=%lld\n",
                               (unsigned long long)cp_next, total_good,
                               primes_in_range);
                        cp_next += report_step;
                    }
                    /* HI checkpoint even if not a multiple of report_step */
                    if (!cp_hi_done && q >= HI) {
                        if (report_step > 0 && (HI % report_step) != 0) {
                            printf("CHECKPOINT %llu good=%lld primes=%lld\n",
                                   (unsigned long long)HI, total_good,
                                   primes_in_range);
                        }
                        cp_hi_done = 1;
                    }
                    if (n >= HI) { stop = 1; break; }
                    if (n >= LO && n < HI) primes_in_range++;
                    npend = 0;
                    last_prime = n;
                }
            } else {
                if (have_last) {
                    u16 cv = cell[idx];
                    int smooth;
                    int code;
                    if (exact_mode) {
                        smooth = ((cv & 0xFFu) >= 1);
                        code = (int)(cv >> 8);
                    } else {
                        int low = (int)(cv & 0xFFu);
                        int lg = low + 4 * __builtin_ctzll(n);
                        smooth = ((int64_t)lg >= T);
                        code = (int)(cv >> 8);
                        if (code == 0 && (n & 1) == 0) code = 1; /* prime 2 */
                    }
                    if (smooth) {
                        if (npend >= MAXPEND - 1) {
                            fprintf(stderr, "ERROR pend overflow at n=%llu\n",
                                    (unsigned long long)n);
                            return 4;
                        }
                        pend_n[npend] = n;
                        pend_c[npend] = (u8)code;
                        npend++;
                    }
                }
            }
        }
        pos = s1;
        if (!stop && s1 == internal_end && !cp_hi_done) {
            /* should not happen because a prime >= HI must appear within gap < SM */
            fprintf(stderr, "ERROR reached internal_end without closing HI\n");
            return 5;
        }
    }
    fclose(fo);
    printf("TOTAL_GOOD %lld\n", total_good);
    printf("PRIMES_IN_RANGE %lld\n", primes_in_range);
    printf("MAX_GAP %d AT_P %llu\n", maxgap, (unsigned long long)maxgap_p);
    printf("MAX_QUAL %d AT_P %llu\n", maxqual, (unsigned long long)maxqual_p);
    return 0;
}
