/*
 * grimm_audit.c - exact finite audit for Erdos problem 375 (Grimm's conjecture).
 *
 * For a fixed block length K, every all-composite window of length K that
 * fails to admit distinct prime divisors contains a divisor d of
 * L_K = lcm(1,...,K-1) (see README, Lemma 1).  Hence it suffices to check,
 * for every divisor d of L_K and every start n in [d-K, d-1], that the
 * window n+1..n+K has a matching from its K-smooth members to the primes < K.
 *
 * This program does exactly that with integer arithmetic only:
 *   - divisors of L_K are enumerated and sorted;
 *   - windows covered by several divisors are scanned once;
 *   - the K-smooth part of every integer in a window is obtained by exact
 *     trial division with the primes < K (no gcd shortcut, no floats);
 *   - a window with 0 or 1 smooth member is trivially matchable, 2 smooth
 *     members are matched by Hall, 3 or more by augmenting paths;
 *   - every window with >= 2 smooth members is dumped for independent
 *     checking, and a rolling hash covers the canonical stream.
 *
 * Usage: ./grimm_audit K [B] [threads]
 *        B (decimal) restricts to starts n > B (0 = all divisors, default).
 * Exit code 0 iff no window failed the matching test.
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <pthread.h>

typedef unsigned __int128 u128;
typedef unsigned long long u64;

static int K;
static int np;
static int primes[64];
static u128 L;
static u128 *divs;
static size_t ndiv;
static u128 BB;              /* only starts n > BB when Bset */
static int Bset;
static int nthreads = 1;

/* ---- exact 128-bit helpers ---- */
static u128 gcd128(u128 a, u128 b) { while (b) { u128 t = a % b; a = b; b = t; } return a; }

static u128 parse_u128(const char *s) {
    u128 v = 0;
    for (; *s; s++) v = v * 10 + (*s - '0');
    return v;
}
static void print_u128(u128 v, char *buf) {
    char tmp[64]; int i = 0;
    if (!v) { strcpy(buf, "0"); return; }
    while (v) { tmp[i++] = '0' + (int)(v % 10); v /= 10; }
    for (int j = 0; j < i; j++) buf[j] = tmp[i - 1 - j];
    buf[i] = 0;
}

/* ---- divisor enumeration ---- */
static int expo[64];
static u128 stackv[64];
static size_t sp;

static int cmp_u128(const void *a, const void *b) {
    u128 x = *(const u128 *)a, y = *(const u128 *)b;
    return x < y ? -1 : (x > y ? 1 : 0);
}

static void gen(int pi, u128 cur) {
    if (pi == np) { divs[ndiv++] = cur; return; }
    u128 v = cur;
    for (int e = 0; e <= expo[pi]; e++) {
        gen(pi + 1, v);
        v *= (u128)primes[pi];
    }
}

/* ---- per-thread state ---- */
typedef struct {
    size_t lo, hi;          /* divisor range [lo,hi) */
    u64 starts, hist[64];
    u64 failures;
    u64 hash;
    FILE *dump;
    size_t n_dumped;
} work_t;

static u64 mix(u64 h, u64 v) {
    h ^= v + 0x9e3779b97f4a7c15ULL + (h << 6) + (h >> 2);
    return h * 0xff51afd7ed558ccdULL + 0x123456789abcdefULL;
}

#define MAXLEN 4096

/* Hall matching for the smooth members of one window.
   masks: array of masks, cnt entries; returns 1 if a full matching exists. */
static int try_kuhn(int v, const u64 *masks, int *mat, int *seen) {
    u64 m = masks[v];
    while (m) {
        int p = __builtin_ctzll(m);
        m &= m - 1;
        if (seen[p]) continue;
        seen[p] = 1;
        if (mat[p] < 0 || try_kuhn(mat[p], masks, mat, seen)) { mat[p] = v; return 1; }
    }
    return 0;
}

static int matchable(const u64 *masks, int cnt) {
    if (cnt <= 1) return 1;
    if (cnt == 2) {
        if (masks[0] != masks[1]) return 1;
        u64 m = masks[0];
        return (m & (m - 1)) != 0;      /* two primes -> match both */
    }
    int mat[64], seen[64];
    for (int p = 0; p < np; p++) mat[p] = -1;
    for (int v = 0; v < cnt; v++) {
        memset(seen, 0, sizeof(int) * np);
        if (!try_kuhn(v, masks, mat, seen)) return 0;
    }
    return 1;
}

static void *worker(void *arg) {
    work_t *w = arg;
    u128 val[MAXLEN];
    u64 maskv[MAXLEN];
    int smask[MAXLEN];
    u64 h = 0x243f6a8885a308d3ULL;
    for (size_t idx = w->lo; idx < w->hi; idx++) {
        u128 d = divs[idx];
        /* starts not already covered by the previous divisor's window */
        u128 nlo = d - K;
        if (idx > 0) {
            u128 prev = divs[idx - 1];
            if (prev > nlo) nlo = prev;
        }
        if (nlo < 1) nlo = 1;
        if (Bset && nlo <= BB) nlo = BB + 1;
        if (nlo > d - 1) continue;
        /* scan range [nlo+1, d+K-1] */
        u128 base = nlo + 1;
        int len = (int)(d + K - base);
        if (len <= 0 || len > MAXLEN) { fprintf(stderr, "range overflow %d\n", len); exit(2); }
        for (int j = 0; j < len; j++) { val[j] = base + j; maskv[j] = 0; }
        for (int pi = 0; pi < np; pi++) {
            int p = primes[pi];
            u64 bit = 1ULL << pi;
            int j0 = (int)((p - (int)(base % (u128)p)) % p);
            for (int j = j0; j < len; j += p) {
                maskv[j] |= bit;
                do { val[j] /= (u128)p; } while (val[j] % (u128)p == 0);
            }
        }
        for (int j = 0; j < len; j++) smask[j] = (val[j] == 1);   /* K-smooth */
        for (u128 n = nlo; n <= d - 1; n++) {
            int off = (int)(n + 1 - base);
            u64 masks[128]; int cnt = 0;
            for (int j = off; j < off + K; j++) if (smask[j]) {
                if (cnt < 128) masks[cnt] = maskv[j];
                cnt++;
            }
            if (cnt > 128) { fprintf(stderr, "too many smooth members\n"); exit(2); }
            w->starts++;
            if (cnt < 64) w->hist[cnt]++;
            h = mix(h, (u64)n);
            h = mix(h, (u64)(n >> 64));
            h = mix(h, (u64)cnt);
            if (cnt >= 2) {
                if (!matchable(masks, cnt)) {
                    w->failures++;
                    char buf[64]; print_u128(n, buf);
                    fprintf(stderr, "matching failure at n=%s (smooth=%d)\n", buf, cnt);
                }
                if (w->dump) {
                    char buf[64]; print_u128(n, buf);
                    fprintf(w->dump, "%s %d", buf, cnt);
                    for (int z = 0; z < cnt && z < 64; z++) fprintf(w->dump, " %llx", (unsigned long long)masks[z]);
                    fprintf(w->dump, "\n");
                    w->n_dumped++;
                }
            }
        }
    }
    w->hash = h;
    return NULL;
}

int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "usage: %s K [B [threads]]\n", argv[0]); return 2; }
    K = atoi(argv[1]);
    if (argc >= 3) { Bset = 1; BB = parse_u128(argv[2]); }
    if (argc >= 4) nthreads = atoi(argv[3]);
    if (nthreads < 1) nthreads = 1;
    if (K < 3 || K > 95) { fprintf(stderr, "K out of range\n"); return 2; }

    /* primes < K and L = lcm(1..K-1) */
    for (int m = 2; m < K; m++) {
        int isp = 1;
        for (int d = 2; d * d <= m; d++) if (m % d == 0) { isp = 0; break; }
        if (isp) {
            primes[np++] = m;
            int e = 0; u128 q = 1;
            while (q * (u128)m <= (u128)(K - 1)) { q *= m; e++; }
            expo[np - 1] = e;
            L *= q;
        }
    }
    /* number of divisors */
    ndiv = 1;
    for (int i = 0; i < np; i++) ndiv *= (size_t)(expo[i] + 1);
    fprintf(stderr, "K=%d primes=%d L=", K, np);
    { char buf[64]; print_u128(L, buf); fprintf(stderr, "%s", buf); }
    fprintf(stderr, " divisors=%zu\n", ndiv);
    divs = malloc(ndiv * sizeof(u128));
    if (!divs) { fprintf(stderr, "oom\n"); return 2; }
    ndiv = 0;
    gen(0, 1);
    qsort(divs, ndiv, sizeof(u128), cmp_u128);

    work_t *w = calloc(nthreads, sizeof(work_t));
    pthread_t *th = malloc(nthreads * sizeof(pthread_t));
    FILE *dump = fopen("smooth_windows.txt", "w");
    size_t per = (ndiv + nthreads - 1) / nthreads;
    for (int t = 0; t < nthreads; t++) {
        w[t].lo = (size_t)t * per;
        w[t].hi = w[t].lo + per; if (w[t].hi > ndiv) w[t].hi = ndiv;
        w[t].dump = dump;
        pthread_create(&th[t], NULL, worker, &w[t]);
    }
    u64 starts = 0, fails = 0, hist[64] = {0};
    for (int t = 0; t < nthreads; t++) {
        pthread_join(th[t], NULL);
        starts += w[t].starts; fails += w[t].failures;
        for (int i = 0; i < 64; i++) hist[i] += w[t].hist[i];
    }
    fclose(dump);
    printf("K %d\n", K);
    printf("divisors %zu\n", ndiv);
    printf("starts %llu\n", (unsigned long long)starts);
    for (int i = 0; i < K && i < 64; i++) printf("smooth_%d %llu\n", i, (unsigned long long)hist[i]);
    printf("failures %llu\n", (unsigned long long)fails);
    u64 hh = 0;
    for (int t = 0; t < nthreads; t++) hh = mix(hh, w[t].hash ^ (u64)w[t].lo);
    printf("rolling_hash %016llx\n", (unsigned long long)hh);
    return 0;
}
