/*
 * check458.c -- exact verification for Erdos problem #458.
 *
 * Statement (erdosproblems.com/458):
 *   lcm(1..p_{k+1}-1) < p_k * lcm(1..p_k) for all k >= 1.
 *
 * Valuation transport (exact identity):
 *   lcm(1..n) = prod_{q prime <= n} q^{floor(log_q n)}, hence
 *   R_k := lcm(1..p_{k+1}-1)/lcm(1..p_k) = prod{ q : q^a in (p_k, p_{k+1}), a >= 2, q prime }
 *   (no prime lies strictly between consecutive primes, and a prime power q^a with
 *   a >= 2 can never equal a prime), and the claim is R_k < p_k.
 *
 * This program enumerates every prime power pp = q^a <= N (q prime, a >= 2),
 * merges them in increasing order, finds a prime strictly between every two
 * consecutive prime powers, and for the (rare) runs where no prime lies between
 * them it reconstructs the enclosing prime gap, multiplies the bases q of the
 * prime powers in that gap, and compares the product with the lower prime.
 *
 * Primality: deterministic Miller-Rabin with the 7-base set
 *   {2, 325, 9375, 28178, 450775, 9780504, 1795265022},
 * proven correct for every n < 2^64 (Sinclair; see also Forisek-Jancina).
 *
 * Usage:
 *   check458 [N]                      full check for all gaps with p_{k+1} <= N
 *   check458 N --window X W           dump every prime power in [X, X+W] as
 *                                     "pp base prev_prime next_prime"
 *   check458 N --window X W --drop-primes 11,13
 *                                     control: pretend 11 and 13 are not prime
 *                                     (the checker must then report a failure)
 *
 * Default N = 2^64 - 59 = 18446744073709551557 (largest prime below 2^64).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
#include <time.h>

#ifdef _OPENMP
#include <omp.h>
#endif

typedef uint64_t u64;
typedef unsigned __int128 u128;

static const u64 N_DEFAULT = 18446744073709551557ULL; /* 2^64 - 59, prime */

/* optional control: primes to pretend are composite */
static u64 dropped[8];
static int ndropped = 0;
static int is_dropped(u64 p)
{
    for (int i = 0; i < ndropped; i++) if (dropped[i] == p) return 1;
    return 0;
}

/* ------------------------------------------------------------------ */
/* deterministic 64-bit Miller-Rabin                                    */
/* ------------------------------------------------------------------ */
static inline u64 mulmod(u64 a, u64 b, u64 m) { return (u64)(((u128)a * b) % m); }

static u64 powmod(u64 a, u64 e, u64 m)
{
    u64 r = 1 % m;
    a %= m;
    while (e) {
        if (e & 1) r = mulmod(r, a, m);
        a = mulmod(a, a, m);
        e >>= 1;
    }
    return r;
}

static int is_prime64(u64 n)
{
    if (n < 2 || is_dropped(n)) return 0;
    static const u64 sp[12] = {2,3,5,7,11,13,17,19,23,29,31,37};
    for (int i = 0; i < 12; i++) {
        if (n == sp[i]) return 1;
        if (n % sp[i] == 0) return 0;
    }
    u64 d = n - 1;
    int s = 0;
    while (!(d & 1)) { d >>= 1; s++; }
    static const u64 base[7] = {2, 325, 9375, 28178, 450775, 9780504, 1795265022};
    for (int i = 0; i < 7; i++) {
        u64 a = base[i] % n;
        if (a == 0) continue;
        u64 x = powmod(a, d, n);
        if (x == 1 || x == n - 1) continue;
        int composite = 1;
        for (int r = 1; r < s; r++) {
            x = mulmod(x, x, n);
            if (x == n - 1) { composite = 0; break; }
        }
        if (composite) return 0;
    }
    return 1;
}

/* ------------------------------------------------------------------ */
/* sieve of Eratosthenes over the odd numbers                           */
/* ------------------------------------------------------------------ */
typedef struct { u64 *bits; u64 limit; } sieve_t;

static u64 isqrt_u64(u64 x)
{
    u64 r = (u64)sqrtl((long double)x);
    while (r > 0 && (u128)r * r > x) r--;
    while ((u128)(r + 1) * (r + 1) <= x) r++;
    return r;
}

static void sieve_init(sieve_t *s, u64 limit)
{
    s->limit = limit;
    u64 nbits = limit / 2 + 1;             /* odd n = 2i+1, i = n>>1 */
    u64 words = (nbits + 63) / 64;
    s->bits = malloc(words * 8);
    if (!s->bits) { fprintf(stderr, "out of memory\n"); exit(2); }
    memset(s->bits, 0xFF, words * 8);
    s->bits[0] &= ~1ULL;                   /* 1 is not prime */
    u64 sq = isqrt_u64(limit);
    for (u64 p = 3; p <= sq; p += 2)
        if ((s->bits[(p >> 1) >> 6] >> ((p >> 1) & 63)) & 1)
            for (u64 m = p * p; m <= limit; m += 2 * p)
                s->bits[(m >> 1) >> 6] &= ~(1ULL << ((m >> 1) & 63));
}

static inline int is_prime_sieve(const sieve_t *s, u64 n)
{
    if (n == 2) return 1;
    if (n < 2 || !(n & 1)) return 0;
    return (int)((s->bits[(n >> 1) >> 6] >> ((n >> 1) & 63)) & 1);
}


/* ------------------------------------------------------------------ */
/* prime-power entries                                                 */
/* ------------------------------------------------------------------ */
typedef struct { u64 pp; u64 base; } ppent;

static int cmp_pp(const void *a, const void *b)
{
    u64 x = ((const ppent *)a)->pp, y = ((const ppent *)b)->pp;
    return (x < y) ? -1 : (x > y);
}

/* largest prime < x */
static u64 prev_prime(u64 x)
{
    if (x <= 2) return 0;
    u64 n = x - 1;
    if (!(n & 1)) n = (n == 2) ? 2 : n - 1;
    while (n > 2) {
        if (is_prime64(n)) return n;
        n -= 2;
    }
    return 2;
}

/* smallest prime > x (0 if none below 2^64) */
static u64 next_prime(u64 x)
{
    if (x < 2) return 2;
    u64 n = x + 1;
    if (!(n & 1)) n++;
    while (n > x) { /* no overflow guard needed: n stays <= N_DEFAULT + small */
        if (is_prime64(n)) return n;
        n += 2;
        if (n < x) break;
    }
    return 0;
}

/* smallest prime strictly between lo and hi, or 0 */
static u64 find_prime_between(u64 lo, u64 hi)
{
    u64 n = lo + 1;
    if (!(n & 1)) n++;
    for (; n < hi; n += 2)
        if (is_prime64(n)) return n;
    return 0;
}

typedef struct { u64 lo, base_lo, hi, base_hi; } badent;

static int cmp_bad(const void *a, const void *b)
{
    u64 x = ((const badent *)a)->lo, y = ((const badent *)b)->lo;
    return (x < y) ? -1 : (x > y);
}

#define BATCH  (1u << 20)
#define BADCAP 4096

int main(int argc, char **argv)
{
    u64 N = N_DEFAULT;
    int win_mode = 0;
    u64 win_x = 0, win_w = 0;

    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "--window")) {
            win_mode = 1;
            win_x = strtoull(argv[++i], 0, 10);
            win_w = strtoull(argv[++i], 0, 10);
        } else if (!strcmp(argv[i], "--drop-primes")) {
            char *tok = strtok(argv[++i], ",");
            while (tok && ndropped < 8) {
                dropped[ndropped++] = strtoull(tok, 0, 10);
                tok = strtok(NULL, ",");
            }
        } else {
            N = strtoull(argv[i], 0, 10);
        }
    }
    if (N > N_DEFAULT) {
        fprintf(stderr, "N must be <= %llu (this build is 64-bit bounded)\n",
                (unsigned long long)N_DEFAULT);
        return 2;
    }

    struct timespec t0, t1;
    clock_gettime(CLOCK_MONOTONIC, &t0);

    u64 L = isqrt_u64(N);                 /* primes q with q^2 <= N */

    printf("# check458: Erdos #458 exact range check\n");
    printf("N %llu\n", (unsigned long long)N);
    printf("sqrt_N %llu\n", (unsigned long long)L);
#ifdef _OPENMP
    printf("threads %d\n", omp_get_max_threads());
#else
    printf("threads 1 (no OpenMP)\n");
#endif
    if (ndropped) {
        printf("# CONTROL: pretending these primes are composite:");
        for (int i = 0; i < ndropped; i++) printf(" %llu", (unsigned long long)dropped[i]);
        printf("\n");
    }

    sieve_t sv;
    sieve_init(&sv, L);

    u64 pi_L = 0;
    for (u64 n = 3; n <= L; n += 2)
        pi_L += is_prime_sieve(&sv, n);
    if (L >= 2) pi_L++;
    printf("pi_sqrt_N %llu\n", (unsigned long long)pi_L);

    /* primes up to floor(N^(1/3)) : needed for prime powers with exponent >= 3 */
    u64 cbrtN = (u64)cbrtl((long double)N);
    while ((u128)(cbrtN + 1) * (cbrtN + 1) * (cbrtN + 1) <= N) cbrtN++;
    while ((u128)cbrtN * cbrtN * cbrtN > N) cbrtN--;

    size_t nsmall = 0;
    for (u64 n = 3; n <= cbrtN; n += 2) nsmall += is_prime_sieve(&sv, n);
    if (cbrtN >= 2) nsmall++;
    u64 *small = malloc((nsmall ? nsmall : 1) * sizeof(u64));
    size_t si = 0;
    if (cbrtN >= 2) small[si++] = 2;
    for (u64 n = 3; n <= cbrtN; n += 2)
        if (is_prime_sieve(&sv, n)) small[si++] = n;

    /* all prime powers q^a <= N with a >= 3, q prime (exact two-pass allocation) */
    size_t hpcap = 0;
    for (size_t i = 0; i < nsmall; i++) {
        u64 q = small[i], pv = q;
        for (int a = 2;; a++) {
            if (pv > N / q) break;
            pv *= q;
            if (a >= 3) hpcap++;
        }
    }
    ppent *hp = malloc((hpcap ? hpcap : 1) * sizeof(ppent));
    size_t nhp = 0;
    for (size_t i = 0; i < nsmall; i++) {
        u64 q = small[i], pv = q;
        for (int a = 2;; a++) {
            if (pv > N / q) break;
            pv *= q;
            if (a >= 3) { hp[nhp].pp = pv; hp[nhp].base = q; nhp++; }
        }
    }
    qsort(hp, nhp, sizeof(ppent), cmp_pp);

    /* merge the square stream (q^2, q prime) with hp; batch and check pairs */
    ppent *buf = malloc((BATCH + 1) * sizeof(ppent));
    badent *bad = malloc(BADCAP * sizeof(badent));
    size_t nbad = 0;

    u64 sq_q = 2;                        /* current prime of the square stream */
    u64 sq_val = 4;
    int sq_alive = (4 <= N);
    u64 odd_cand = 3;
    size_t hpi = 0;
    ppent carry = {0, 0};
    u64 maxdist = 0, npairs = 0, npps = 0;

    while (!win_mode) {
        size_t blen = 0;
        if (carry.pp) { buf[blen++] = carry; carry.pp = 0; }
        while (blen < BATCH) {
            int have_sq = sq_alive, have_hp = (hpi < nhp);
            if (!have_sq && !have_hp) break;
            if (have_sq && (!have_hp || sq_val <= hp[hpi].pp)) {
                buf[blen].pp = sq_val;
                buf[blen].base = sq_q;
                blen++;
                /* advance square stream */
                u64 q = 0;
                while (odd_cand <= L) {
                    u64 c = odd_cand; odd_cand += 2;
                    if (!is_dropped(c) && (is_prime_sieve(&sv, c))) { q = c; break; }
                }
                if (q == 0 || q > L) sq_alive = 0;
                else { sq_q = q; sq_val = q * q; if (sq_val > N) sq_alive = 0; }
            } else {
                buf[blen] = hp[hpi++];
                blen++;
            }
        }
        npps += blen;
        if (blen < 2) { if (blen == 1) carry = buf[0]; break; }

        long np = (long)blen - 1;
        npairs += (u64)np;
        u64 batch_maxd = 0;
#ifdef _OPENMP
        #pragma omp parallel for schedule(static) reduction(max:batch_maxd)
#endif
        for (long i = 0; i < np; i++) {
            u64 lo = buf[i].pp, hi = buf[i + 1].pp;
            u64 pr = find_prime_between(lo, hi);
            if (pr) {
                u64 d = pr - lo;
                if (d > batch_maxd) batch_maxd = d;
            } else {
#ifdef _OPENMP
                #pragma omp critical
#endif
                {
                    if (nbad < BADCAP) {
                        bad[nbad].lo = lo;  bad[nbad].base_lo = buf[i].base;
                        bad[nbad].hi = hi;  bad[nbad].base_hi = buf[i + 1].base;
                        nbad++;
                    }
                }
            }
        }
        if (batch_maxd > maxdist) maxdist = batch_maxd;
        carry = buf[blen - 1];
    }

    if (!win_mode) {
        printf("prime_powers %llu\n", (unsigned long long)npps);
        printf("pairs %llu\n", (unsigned long long)npairs);
        printf("max_gap_search_distance %llu\n", (unsigned long long)maxdist);
    }

    if (win_mode) {
        /* dump mode: re-walk the pp stream and print entries in [win_x, win_x+win_w] */
        u64 q = 2; int alive = (4 <= N); u64 val = 4;
        u64 cand = 3; size_t hi = 0;
        u64 lo = win_x, hiw = win_x + win_w;
        if (hiw < win_x) hiw = N;
        printf("# window %llu %llu\n", (unsigned long long)lo, (unsigned long long)hiw);
        for (;;) {
            int hs = alive, hh = (hi < nhp);
            if (!hs && !hh) break;
            u64 v; u64 b;
            if (hs && (!hh || val <= hp[hi].pp)) {
                v = val; b = q;
                u64 nq = 0;
                while (cand <= L) {
                    u64 c = cand; cand += 2;
                    if (!is_dropped(c) && (is_prime_sieve(&sv, c))) { nq = c; break; }
                }
                if (nq == 0 || nq > L) alive = 0;
                else { q = nq; val = nq * nq; if (val > N) alive = 0; }
            } else {
                v = hp[hi].pp; b = hp[hi].base; hi++;
            }
            if (v >= lo && v <= hiw)
                printf("%llu %llu %llu %llu\n", (unsigned long long)v, (unsigned long long)b,
                       (unsigned long long)prev_prime(v), (unsigned long long)next_prime(v));
            if (v > hiw) break;
        }
    }

    size_t ngroups = 0, nfail = 0;
    double best = 0.0;
    if (!win_mode) {
    /* group runs of prime powers with no prime between them */
    qsort(bad, nbad, sizeof(badent), cmp_bad);
    printf("bad_pairs %llu\n", (unsigned long long)nbad);
    size_t i = 0;
    while (i < nbad) {
        size_t j = i;
        u64 lo = bad[i].lo, hi = bad[i].hi;
        while (j + 1 < nbad && bad[j + 1].lo <= hi) {
            j++;
            if (bad[j].hi > hi) hi = bad[j].hi;
        }
        /* endpoints of the group */
        size_t ne = 2 * (j - i + 1);
        ppent *ep = malloc(ne * sizeof(ppent));
        size_t m = 0;
        for (size_t t = i; t <= j; t++) {
            ep[m].pp = bad[t].lo; ep[m].base = bad[t].base_lo; m++;
            ep[m].pp = bad[t].hi; ep[m].base = bad[t].base_hi; m++;
        }
        qsort(ep, m, sizeof(ppent), cmp_pp);
        /* dedupe + product with early exit at the lower prime */
        u64 pk = prev_prime(lo);
        u64 pk1 = next_prime(hi);
        u64 prod = 1;
        int fail = 0;
        size_t cnt = 0;
        printf("group p_k %llu p_k+1 %llu powers", (unsigned long long)pk, (unsigned long long)pk1);
        for (size_t t = 0; t < m; t++) {
            if (t && ep[t].pp == ep[t - 1].pp) continue;
            printf(" %llu^?[%llu]", (unsigned long long)ep[t].pp, (unsigned long long)ep[t].base);
            cnt++;
            if (!fail) {
                if (prod > pk / ep[t].base) fail = 1;
                else prod *= ep[t].base;
            }
        }
        double ratio = (double)prod / (double)pk;
        if (!fail && ratio > best) best = ratio;
        printf(" product %llu ratio %.9f %s\n", (unsigned long long)prod, ratio,
               fail ? "FAIL" : "pass");
        if (fail) nfail++;
        ngroups++;
        free(ep);
        i = j + 1;
    }
    printf("groups %llu\n", (unsigned long long)ngroups);
    printf("failures %llu\n", (unsigned long long)nfail);
    printf("max_group_ratio %.9f\n", best);
    printf("# single-power-power gaps: ratio q/p_k <= sqrt(p_k+1-1)/p_k <= sqrt(2/p_k) < 2/3 for p_k >= 5;\n");
    printf("# the only remaining cases are p_k in {2,3}: (2,3) is empty, (3,5) holds 4=2^2 with ratio 2/3.\n");
    } /* end !win_mode report */

    clock_gettime(CLOCK_MONOTONIC, &t1);
    double dt = (t1.tv_sec - t0.tv_sec) + 1e-9 * (t1.tv_nsec - t0.tv_nsec);
    printf("wall_seconds %.3f\n", dt);
    printf("VERDICT %s\n", nfail ? "FAIL" : "PASS");
    return nfail ? 1 : 0;
}
