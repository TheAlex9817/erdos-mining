/*
 * exact_scan.c -- independent exhaustive scanner for Erdős problem #389.
 *
 * For n >= 1, a = n-1, N = n+k-1, the divisibility
 *     n(n+1)...(n+k-1) | (n+k)...(n+2k-1)
 * is equivalent to D_p(N) := v_p(a!) + v_p((2N-a)!) - 2 v_p(N!) >= 0
 * for every prime p.
 *
 * Necessary large-prime obstruction (proved in README):
 * if p > a divides m = N-r with 2r < a and p^2 > 2m, then D_p(N) = -1.
 * Hence every one of the h = ceil(a/2) integers N, N-1, ..., N-h+1
 * must have no prime factor p > a with p^2 > 2m.  The scanner sieves
 * this necessary condition over an interval and checks survivors
 * exactly by factoring those h integers and evaluating D_p at every
 * prime divisor (if D_p < 0 for some p, then p divides N-r for some
 * r < a/2).
 *
 * Usage:
 *   exact_scan <n> <N_lo> <N_hi> [--pair] [--witness N]
 * --pair checks both n and n+1 (for even n >= 4 they share h and the
 * same set of primes p > a) and reports the least witness in range for
 * each.
 */
#define _GNU_SOURCE
#include <inttypes.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static uint32_t *primes;
static size_t nprimes;

static void gen_primes(uint64_t limit) {
    if (limit < 2) limit = 2;
    uint8_t *comp = calloc((size_t)limit + 1, 1);
    if (!comp) { fprintf(stderr, "calloc failed\n"); exit(1); }
    for (uint64_t i = 2; i * i <= limit; i++)
        if (!comp[i])
            for (uint64_t j = i * i; j <= limit; j += i) comp[j] = 1;
    size_t cnt = 0;
    for (uint64_t i = 2; i <= limit; i++) if (!comp[i]) cnt++;
    primes = malloc(cnt * sizeof(uint32_t));
    if (!primes) { fprintf(stderr, "malloc failed\n"); exit(1); }
    nprimes = 0;
    for (uint64_t i = 2; i <= limit; i++)
        if (!comp[i]) primes[nprimes++] = (uint32_t)i;
    free(comp);
}

static uint64_t isqrt64(uint64_t x) {
    uint64_t r = (uint64_t)sqrt((long double)x);
    while (r + 1 <= x / (r + 1)) r++;
    while (r > 0 && r > x / r) r--;
    return r;
}

static int factor_distinct(uint64_t x, uint64_t *out, int cap) {
    int cnt = 0;
    for (size_t i = 0; i < nprimes; i++) {
        uint64_t p = primes[i];
        if (p * p > x) break;
        if (x % p == 0) {
            if (cnt < cap) out[cnt++] = p;
            do { x /= p; } while (x % p == 0);
        }
    }
    if (x > 1 && cnt < cap) out[cnt++] = x;
    return cnt;
}

static uint64_t legendre_vp_fact(uint64_t n, uint64_t p) {
    uint64_t s = 0;
    while (n) { n /= p; s += n; }
    return s;
}

static int exact_is_witness(int n, uint64_t N, uint64_t *bad_p_out) {
    uint64_t a = (uint64_t)n - 1;
    if (N <= a) return 0;
    uint64_t h = (a + 1) / 2;
    uint64_t ps[4096];
    int np = 0;
    for (uint64_t r = 0; r < h; r++) {
        uint64_t m = N - r;
        int c = factor_distinct(m, ps + np, (int)(sizeof(ps)/sizeof(ps[0])) - np);
        np += c;
    }
    for (int i = 0; i < np; i++) {
        for (int j = i + 1; j < np; j++) {
            if (ps[j] == ps[i]) { ps[j] = ps[--np]; j--; }
        }
    }
    uint64_t twoNa = 2 * N - a;
    for (int i = 0; i < np; i++) {
        uint64_t p = ps[i];
        uint64_t lhs = legendre_vp_fact(a, p) + legendre_vp_fact(twoNa, p);
        uint64_t rhs = 2 * legendre_vp_fact(N, p);
        if (lhs < rhs) {
            if (bad_p_out) *bad_p_out = p;
            return 0;
        }
    }
    return 1;
}

int main(int argc, char **argv) {
    if (argc < 4) {
        fprintf(stderr, "usage: %s n N_lo N_hi [--pair] [--witness N]\n", argv[0]);
        return 2;
    }
    int n = atoi(argv[1]);
    uint64_t N_lo = strtoull(argv[2], NULL, 10);
    uint64_t N_hi = strtoull(argv[3], NULL, 10);
    int pair_mode = 0, single = 0;
    uint64_t singleN = 0;
    for (int i = 4; i < argc; i++) {
        if (strcmp(argv[i], "--pair") == 0) pair_mode = 1;
        else if (strcmp(argv[i], "--witness") == 0 && i + 1 < argc) {
            single = 1; singleN = strtoull(argv[++i], NULL, 10);
        }
    }
    uint64_t a = (uint64_t)n - 1;
    uint64_t h = (a + 1) / 2;
    if (n < 1) { fprintf(stderr, "n must be >= 1\n"); return 2; }
    if (n < 4 && pair_mode) { fprintf(stderr, "--pair requires n >= 4\n"); return 2; }

    uint64_t need = isqrt64(2 * (pair_mode ? N_hi + 1 : N_hi)) + 3;
    if (need < a + 4) need = a + 4;
    uint64_t t0 = (uint64_t)time(NULL);
    gen_primes(need);

    if (single) {
        uint64_t bp = 0;
        int ok = exact_is_witness(n, singleN, &bp);
        if (ok) printf("WITNESS n=%d N=%" PRIu64 " k=%" PRIu64 "\n",
                       n, singleN, singleN - a);
        else printf("FAILS n=%d N=%" PRIu64 " k=%" PRIu64 " p=%" PRIu64 "\n",
                    n, singleN, singleN - a, bp);
        return ok ? 0 : 1;
    }

    if (N_lo < (uint64_t)n) N_lo = n;
    const uint64_t W = 1u << 15;
    uint64_t *rem = malloc((W + h + 32) * sizeof(uint64_t));
    uint8_t *bad = malloc(W + h + 32);
    if (!rem || !bad) { fprintf(stderr, "alloc failed\n"); return 1; }

    uint64_t candidates = 0, rejected = 0, processed = 0;
    int found1 = 0, found2 = 0;
    uint64_t Nfound1 = 0, Nfound2 = 0;

    for (uint64_t bl = N_lo; bl < N_hi && !(pair_mode ? (found1 && found2) : found1); bl += W) {
        uint64_t br = bl + W; if (br > N_hi) br = N_hi;
        uint64_t m0 = bl - (h - 1);
        uint64_t m1 = br;
        size_t len = (size_t)(m1 - m0);
        for (size_t i = 0; i < len; i++) { rem[i] = m0 + (uint64_t)i; bad[i] = 0; }

        for (size_t pi = 0; pi < nprimes; pi++) {
            uint64_t p = primes[pi];
            if (p > a && p * p > 2 * (m1 - 1)) break;
            uint64_t first = ((m0 + p - 1) / p) * p;
            uint64_t p2 = p * p;
            int over_a = (p > a);
            for (uint64_t m = first; m < m1; m += p) {
                size_t idx = (size_t)(m - m0);
                uint64_t v = rem[idx];
                do { v /= p; } while (v % p == 0);
                rem[idx] = v;
                if (over_a && p2 > 2 * m) bad[idx] = 1;
            }
        }
        for (size_t i = 0; i < len; i++)
            if (rem[i] > 1) bad[i] = 1;

        int bcnt = 0;
        for (uint64_t r = 0; r < h; r++)
            bcnt += bad[(size_t)(bl - r - m0)] != 0;

        for (uint64_t N = bl; N < br; N++) {
            if (N > bl) {
                bcnt += bad[(size_t)(N - m0)] != 0;
                bcnt -= bad[(size_t)(N - h - m0)] != 0;
            }
            processed++;
            if (bcnt == 0) {
                candidates++;
                int ok1 = 0, ok2 = 0;
                if (!found1) ok1 = exact_is_witness(n, N, NULL);
                if (pair_mode && !found2) ok2 = exact_is_witness(n + 1, N, NULL);
                if (ok1) { found1 = 1; Nfound1 = N; }
                if (ok2) { found2 = 1; Nfound2 = N; }
                if (!ok1 && !ok2) rejected++;
                if ((pair_mode && found1 && found2) || (!pair_mode && found1)) break;
            }
        }
        uint64_t now = (uint64_t)time(NULL);
        if (((bl - N_lo) / W) % 256 == 0) {
            fprintf(stderr, "progress n=%d N~%" PRIu64 " processed=%" PRIu64
                    " cand=%" PRIu64 " rej=%" PRIu64 " t=%" PRIu64 "s\n",
                    n, bl, processed, candidates, rejected, now - t0);
        }
    }
    if (found1)
        printf("WITNESS n=%d N=%" PRIu64 " k=%" PRIu64 "\n", n, Nfound1, Nfound1 - a);
    else
        printf("NONE n=%d range=[%" PRIu64 ",%" PRIu64 ")\n", n, N_lo, N_hi);
    if (pair_mode) {
        if (found2)
            printf("WITNESS n=%d N=%" PRIu64 " k=%" PRIu64 "\n",
                   n + 1, Nfound2, Nfound2 - (uint64_t)n);
        else
            printf("NONE n=%d range=[%" PRIu64 ",%" PRIu64 ")\n", n + 1, N_lo, N_hi);
    }
    uint64_t t1 = (uint64_t)time(NULL);
    fprintf(stderr, "DONE n=%d processed=%" PRIu64 " cand=%" PRIu64
            " rej=%" PRIu64 " time=%" PRIu64 "s\n",
            n, processed, candidates, rejected, t1 - t0);
    free(rem); free(bad); free(primes);
    return (found1 && (!pair_mode || found2)) ? 0 : 1;
}
