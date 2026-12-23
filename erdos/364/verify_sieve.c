/*
 * verify_sieve.c -- independent verifier for the powerful-number stream.
 *
 * This program deliberately uses a different algorithm from search.c.
 * search.c generates numbers through the unique representation m = a^2 b^3;
 * this program applies the definition directly with an exact factor-removal
 * sieve over segments:
 *
 *   val[n] := n; for every prime p <= sqrt(R):
 *       remove p from val[n] as often as possible, counting e = v_p(n);
 *       if e == 1 then n is not powerful.
 *   after all p <= sqrt(R): any val[n] > 1 is a single prime > sqrt(R)
 *   with exponent one, so n is not powerful either.
 *   Hence n is powerful iff val[n] == 1 at the end (n = 1 included).
 *
 * The primes p <= sqrt(R) are complete for this test: a leftover > 1 after
 * removing all of them is a prime q > sqrt(R), and q^2 > R >= n, so its
 * exponent in n is exactly one.
 *
 * It emits exactly the same canonical stream as search.c -- every powerful
 * number <= V as a little-endian uint64, in increasing order -- so the two
 * SHA-256 digests from hashstream.py are directly comparable.
 *
 * Usage: ./verify_sieve V            (V <= 10^12)
 *        ./verify_sieve V --stream   raw stream on stdout, report on stderr
 *        ./verify_sieve V --pairs DIR
 */
#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <math.h>
#ifdef _OPENMP
#include <omp.h>
#endif

typedef uint64_t u64;
typedef unsigned __int128 u128;

static u64 isqrt_u64(u64 n)
{
    u64 r = (u64)sqrtl((long double)n);
    while ((u128)r * r > n) r--;
    while ((u128)(r + 1) * (r + 1) <= n) r++;
    return r;
}

static double now_seconds(void)
{
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (double)ts.tv_sec + (double)ts.tv_nsec / 1e9;
}

static void put_u64le(FILE *f, u64 v)
{
    unsigned char b[8];
    for (int i = 0; i < 8; i++) b[i] = (unsigned char)(v >> (8 * i));
    fwrite(b, 1, 8, f);
}

typedef struct { u64 *v; size_t n, cap; } Vec;

static void vec_push(Vec *x, u64 v)
{
    if (x->n == x->cap) {
        x->cap = x->cap ? 2 * x->cap : 1024;
        x->v = realloc(x->v, x->cap * sizeof(u64));
        if (!x->v) { fprintf(stderr, "oom\n"); exit(1); }
    }
    x->v[x->n++] = v;
}

int main(int argc, char **argv)
{
    if (argc < 2) { fprintf(stderr, "usage: %s V [--stream] [--pairs DIR]\n", argv[0]); return 2; }
    u64 V = strtoull(argv[1], NULL, 10);
    if (V == 0 || V > 1000000000000ULL) {
        fprintf(stderr, "error: V must be in [1, 10^12]\n");
        return 2;
    }
    int stream = 0;
    const char *pairs_dir = NULL;
    for (int i = 2; i < argc; i++) {
        if (!strcmp(argv[i], "--stream")) stream = 1;
        else if (!strcmp(argv[i], "--pairs") && i + 1 < argc) pairs_dir = argv[++i];
        else { fprintf(stderr, "error: unknown argument %s\n", argv[i]); return 2; }
    }
    FILE *txt = stream ? stderr : stdout;

    double t0 = now_seconds();

    /* primes up to sqrt(V) */
    u64 rmax = isqrt_u64(V);
    unsigned char *comp = calloc(rmax + 1, 1);
    u64 *primes = malloc((rmax / 2 + 16) * sizeof(u64));
    size_t np = 0;
    for (u64 i = 2; i <= rmax; i++) {
        if (comp[i]) continue;
        primes[np++] = i;
        for (u64 j = i * i; j <= rmax; j += i) comp[j] = 1;
    }
    free(comp);

    int nc = 1;
#ifdef _OPENMP
    nc = omp_get_max_threads();
#endif
    if ((u64)nc > V) nc = (int)V;
    Vec *chunks = calloc((size_t)nc, sizeof(Vec));
    if (!chunks) { fprintf(stderr, "oom\n"); return 1; }

    fprintf(txt, "verify_sieve: V=%llu (definition-level factor-removal sieve), "
                 "primes<=%llu: %zu, chunks=%d\n",
            (unsigned long long)V, (unsigned long long)rmax, np, nc);

    const u64 B = 1ULL << 22; /* segment size */

#ifdef _OPENMP
#pragma omp parallel for schedule(dynamic, 1)
#endif
    for (int c = 0; c < nc; c++) {
        u64 lo = (u64)((u128)V * c / nc) + 1;
        u64 hi = (u64)((u128)V * (c + 1) / nc);
        u64 *val = malloc(B * sizeof(u64));
        if (!val) { fprintf(stderr, "oom\n"); exit(1); }
        Vec out = {0};
        for (u64 L = lo; L <= hi; L += B) {
            u64 R = L + B - 1; if (R > hi) R = hi;
            u64 len = R - L + 1;
            for (u64 i = 0; i < len; i++) val[i] = L + i;
            u64 lim = isqrt_u64(R);
            for (size_t ip = 0; ip < np && primes[ip] <= lim; ip++) {
                u64 p = primes[ip];
                u64 m0 = ((L + p - 1) / p) * p;
                for (u64 m = m0; m <= R; m += p) {
                    u64 x = val[m - L];
                    if (x == 0) continue;      /* already not powerful */
                    u64 e = 0;
                    while (x % p == 0) { x /= p; e++; }
                    val[m - L] = (e == 1) ? 0 : x;
                }
            }
            for (u64 i = 0; i < len; i++)
                if (val[i] == 1) vec_push(&out, L + i);
        }
        free(val);
        chunks[c] = out;
    }

    FILE *f1 = NULL, *f2 = NULL, *fr = NULL;
    if (pairs_dir) {
        char path[4096];
        snprintf(path, sizeof path, "%s/pairs_diff1.txt", pairs_dir); f1 = fopen(path, "w");
        snprintf(path, sizeof path, "%s/pairs_diff2.txt", pairs_dir); f2 = fopen(path, "w");
        snprintf(path, sizeof path, "%s/runs.txt", pairs_dir);        fr = fopen(path, "w");
        if (!f1 || !f2 || !fr) { fprintf(stderr, "cannot open pairs files\n"); return 1; }
    }

    u64 count = 0, prev1 = 0, run_start = 0, run_len = 0;
    u64 n_runs2 = 0, n_pairs2 = 0, n_triples = 0;
    for (int c = 0; c < nc; c++) {
        for (size_t i = 0; i < chunks[c].n; i++) {
            u64 v = chunks[c].v[i];
            if (count && v <= prev1) { fprintf(stderr, "error: not increasing\n"); return 1; }
            if (run_len > 0 && v == prev1 + 1) run_len++;
            else {
                if (run_len >= 2) {
                    fprintf(txt, "run: start=%llu end=%llu len=%llu\n",
                            (unsigned long long)run_start, (unsigned long long)prev1,
                            (unsigned long long)run_len);
                    if (fr) fprintf(fr, "%llu %llu %llu\n", (unsigned long long)run_start,
                                    (unsigned long long)prev1, (unsigned long long)run_len);
                    if (run_len >= 3) n_triples += run_len - 2;
                    n_runs2++;
                }
                run_start = v; run_len = 1;
            }
            if (prev1 && v == prev1 + 2) {
                fprintf(txt, "pair2: %llu %llu\n", (unsigned long long)prev1, (unsigned long long)v);
                if (f2) fprintf(f2, "%llu %llu\n", (unsigned long long)prev1, (unsigned long long)v);
                n_pairs2++;
            } else if (prev1 && v == prev1 + 1 && f1) {
                fprintf(f1, "%llu %llu\n", (unsigned long long)prev1, (unsigned long long)v);
            }
            prev1 = v;
            count++;
            if (stream) put_u64le(stdout, v);
        }
    }
    if (run_len >= 2) {
        fprintf(txt, "run: start=%llu end=%llu len=%llu\n",
                (unsigned long long)run_start, (unsigned long long)prev1, (unsigned long long)run_len);
        if (fr) fprintf(fr, "%llu %llu %llu\n", (unsigned long long)run_start,
                        (unsigned long long)prev1, (unsigned long long)run_len);
        if (run_len >= 3) n_triples += run_len - 2;
        n_runs2++;
    }
    fflush(stdout);
    fprintf(txt, "total powerful numbers <= V: %llu\n", (unsigned long long)count);
    fprintf(txt, "runs of length >=2: %llu\n", (unsigned long long)n_runs2);
    fprintf(txt, "pairs differing by 2: %llu\n", (unsigned long long)n_pairs2);
    fprintf(txt, "triples: %llu\n", (unsigned long long)n_triples);
    fprintf(txt, "elapsed: %.2f s\n", now_seconds() - t0);

    for (int c = 0; c < nc; c++) free(chunks[c].v);
    free(chunks);
    free(primes);
    if (f1) fclose(f1);
    if (f2) fclose(f2);
    if (fr) fclose(fr);
    return n_triples ? 3 : 0;
}
