/*
 * Exact finite second moment and gap distribution of squarefree numbers.
 *
 * Convention (Erdos #145):
 *   s_1 = 1 < s_2 = 2 < ... are the squarefree positive integers.
 *   For X >= 1, N(X) = #{ n : s_n <= X }.
 *   The finite sum in the problem is
 *       Q_2(X) = sum_{s_n <= X} (s_{n+1} - s_n)^2.
 *   There are N(X) summands; the last gap ends at the first squarefree
 *   number strictly greater than X.
 *
 *   L_2(X) = Q_2(X) / X          (normalization in Erdos #145)
 *   G_2(X) = Q_2(X) / N(X)       (mean squared gap per gap)
 *
 * The program scans a segmented sieve by multiples of p^2, with a look-ahead
 * past the largest requested X so the crossing gap is included exactly.
 */

#include <inttypes.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define SEG_LEN (1u << 20)
#define MAX_GAP 100000u

typedef struct {
    uint64_t X;
    uint64_t N;
    uint64_t sum_gaps;
    uint64_t sum_gaps_sq;
    uint64_t next_sf;
    uint32_t max_gap;
    uint64_t *hist;
} snapshot_t;

static uint64_t isqrt_u64(uint64_t n) {
    uint64_t r = (uint64_t)sqrtl((long double)n);
    while ((r + 1) <= n / (r + 1)) r++;
    while (r > n / r) r--;
    return r;
}

static int cmp_snapshot(const void *a, const void *b) {
    const snapshot_t *x = (const snapshot_t *)a;
    const snapshot_t *y = (const snapshot_t *)b;
    return (x->X > y->X) - (x->X < y->X);
}

int main(int argc, char **argv) {
    if (argc < 3) {
        fprintf(stderr, "usage: %s OUTDIR X [X ...]\n", argv[0]);
        return 2;
    }
    const char *outdir = argv[1];
    int ncuts = argc - 2;
    snapshot_t *snaps = calloc((size_t)ncuts, sizeof(*snaps));
    if (!snaps) {
        fprintf(stderr, "calloc failed\n");
        return 1;
    }
    uint64_t maxX = 0;
    for (int i = 0; i < ncuts; i++) {
        char *end = NULL;
        uint64_t x = strtoull(argv[i + 2], &end, 10);
        if (!end || *end != '\0' || x < 1) {
            fprintf(stderr, "invalid X: %s\n", argv[i + 2]);
            return 2;
        }
        snaps[i].X = x;
        snaps[i].hist = calloc(MAX_GAP + 1, sizeof(uint64_t));
        if (!snaps[i].hist) {
            fprintf(stderr, "calloc hist failed\n");
            return 1;
        }
        if (x > maxX) maxX = x;
    }
    qsort(snaps, (size_t)ncuts, sizeof(*snaps), cmp_snapshot);

    /* Prime table up to sqrt(maxX + generous look-ahead). */
    uint64_t scan_guard = maxX + 1000000ULL;
    uint64_t prime_limit = isqrt_u64(scan_guard) + 2;
    uint8_t *is_comp = calloc((size_t)prime_limit + 1, 1);
    if (!is_comp) {
        fprintf(stderr, "calloc prime sieve failed\n");
        return 1;
    }
    uint32_t *primes = malloc((size_t)(prime_limit + 1) * sizeof(uint32_t));
    if (!primes) {
        fprintf(stderr, "malloc primes failed\n");
        return 1;
    }
    uint64_t np = 0;
    for (uint64_t i = 2; i <= prime_limit; i++) {
        if (!is_comp[i]) {
            primes[np++] = (uint32_t)i;
            if (i <= prime_limit / i) {
                for (uint64_t j = i * i; j <= prime_limit; j += i) is_comp[j] = 1;
            }
        }
    }
    free(is_comp);

    uint8_t *seg = malloc(SEG_LEN);
    if (!seg) {
        fprintf(stderr, "malloc segment failed\n");
        return 1;
    }
    uint64_t hist[MAX_GAP + 1];
    memset(hist, 0, sizeof(hist));
    uint64_t N = 0, sum_gaps = 0, sum_gaps_sq = 0;
    uint32_t max_gap = 0;
    uint64_t prev = 0; /* previous squarefree number; 0 before s_1 = 1 */
    int next_cut = 0;
    uint64_t L = 1;

    while (next_cut < ncuts) {
        if (L > scan_guard) {
            fprintf(stderr, "look-ahead guard exceeded at L=%" PRIu64 "\n", L);
            return 1;
        }
        uint64_t R = L + SEG_LEN - 1;
        size_t len = SEG_LEN;
        memset(seg, 1, len);

        for (uint64_t pi = 0; pi < np; pi++) {
            uint64_t p = primes[pi];
            uint64_t q = p * p;
            if (q > R) break;
            uint64_t first = ((L + q - 1) / q) * q;
            for (uint64_t m = first; m <= R; m += q) seg[m - L] = 0;
        }

        for (uint64_t m = L; m <= R; m++) {
            if (!seg[m - L]) continue;
            if (m == 1) {
                prev = 1;
                continue;
            }
            if (prev == 0) {
                fprintf(stderr, "internal error: missed s_1=1\n");
                return 1;
            }
            uint64_t g64 = m - prev;
            if (g64 == 0 || g64 > MAX_GAP) {
                fprintf(stderr, "gap %" PRIu64 " out of range at m=%" PRIu64 "\n", g64, m);
                return 1;
            }
            uint32_t g = (uint32_t)g64;
            N++;
            sum_gaps += g;
            sum_gaps_sq += (uint64_t)g * (uint64_t)g;
            hist[g]++;
            if (g > max_gap) max_gap = g;
            prev = m;

            while (next_cut < ncuts && snaps[next_cut].X < m) {
                snapshot_t *s = &snaps[next_cut];
                s->N = N;
                s->sum_gaps = sum_gaps;
                s->sum_gaps_sq = sum_gaps_sq;
                s->next_sf = m;
                s->max_gap = max_gap;
                memcpy(s->hist, hist, sizeof(hist));
                next_cut++;
            }
            if (next_cut >= ncuts) break;
        }
        L = R + 1;
    }
    free(seg);
    free(primes);

    char path[4096];
    snprintf(path, sizeof(path), "%s/moments.csv", outdir);
    FILE *fm = fopen(path, "w");
    if (!fm) {
        fprintf(stderr, "cannot write %s\n", path);
        return 1;
    }
    fprintf(fm, "X,N_squarefree_le_X,gaps_counted,sum_gaps,sum_gaps_squared,first_squarefree_gt_X,max_gap,L2_over_X,mean_gap,mean_square_gap\n");
    for (int i = 0; i < ncuts; i++) {
        snapshot_t *s = &snaps[i];
        long double L2 = (long double)s->sum_gaps_sq / (long double)s->X;
        long double mean_gap = (long double)s->sum_gaps / (long double)s->N;
        long double mean_sq = (long double)s->sum_gaps_sq / (long double)s->N;
        fprintf(fm,
                "%" PRIu64 ",%" PRIu64 ",%" PRIu64 ",%" PRIu64 ",%" PRIu64 ",%" PRIu64 ",%" PRIu32
                ",%.15Lf,%.15Lf,%.15Lf\n",
                s->X, s->N, s->N, s->sum_gaps, s->sum_gaps_sq, s->next_sf, s->max_gap,
                L2, mean_gap, mean_sq);
    }
    fclose(fm);

    for (int i = 0; i < ncuts; i++) {
        snapshot_t *s = &snaps[i];
        snprintf(path, sizeof(path), "%s/gap_distribution_%" PRIu64 ".csv", outdir, s->X);
        FILE *fg = fopen(path, "w");
        if (!fg) {
            fprintf(stderr, "cannot write %s\n", path);
            return 1;
        }
        fprintf(fg, "gap,count,fraction_of_gaps\n");
        for (uint32_t g = 1; g <= s->max_gap; g++) {
            uint64_t c = s->hist[g];
            long double frac = (long double)c / (long double)s->N;
            fprintf(fg, "%" PRIu32 ",%" PRIu64 ",%.15Lf\n", g, c, frac);
        }
        fclose(fg);
        free(s->hist);
    }
    free(snaps);

    printf("wrote moments.csv and %d gap_distribution_*.csv files to %s\n", ncuts, outdir);
    return 0;
}
