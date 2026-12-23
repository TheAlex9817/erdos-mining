/*
 * search242.c -- Erdős–Straus (Erdős problem #242) exhaustive witness search.
 *
 * For every prime p ≡ 1 (mod 24) with p <= N, find the smallest
 * x with floor(p/4) < x < 3p/4 such that
 *
 *     4/p - 1/x = 1/y + 1/z
 *
 * has a solution in integers x < y < z, then record
 * (delta = x - floor(p/4) - 1, y).  z is recomputed exactly by the
 * independent verifier from (p, x, y), so it is not stored.
 *
 * Method.  Fix p prime and x with p/4 < x < 3p/4.  Put
 *      a = 4x - p,   b = p x,   d = a y - b.
 * Then 1/y + 1/z = a/b is equivalent to
 *     (a y - b)(a z - b) = b^2,   i.e.   d | b^2,  d ≡ -b (mod a),
 * with y = (b+d)/a and z = (b + b^2/d)/a.  Since p is prime and x < p,
 * gcd(a, b) = 1, so a divisor d of b^2 = p^2 x^2 is d = e p^j with
 * e | x^2 and 0 <= j <= 2.  Divisors e of x^2 are generated from the
 * prime factorisation of x (x < N, so the sieve's prime list suffices).
 *
 * Every accepted witness is re-checked inside the program with 128-bit
 * exact arithmetic: 4*x*y*z == p*(x*y + y*z + z*x) and x < y < z.
 *
 * Why primes p ≡ 1 (mod 24) suffice is the reduction lemma documented in
 * README.md and checked by verify242.py.
 *
 * Build:
 *   gcc -O2 -march=native -std=c11 -o search242 search242.c
 *
 * Usage:
 *   ./search242 --N 10000000 --cert cert242_1e7.bin \
 *               [--stats stats.txt] \
 *               [--triples triples.txt --triples-max-p 1000000]
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <inttypes.h>
#include <time.h>

typedef unsigned __int128 u128;
typedef uint64_t u64;
typedef uint32_t u32;
typedef uint16_t u16;

static u64 N;
static unsigned char *comp;
static u32 *primes;
static u64 nprimes;

#define DIVMAX 200000
static u64 divs[DIVMAX];
static int ndivs;

static int cmp_u64(const void *pa, const void *pb) {
    u64 a = *(const u64 *)pa, b = *(const u64 *)pb;
    return (a < b) ? -1 : (a > b) ? 1 : 0;
}

static void gen_divs(int k, int nf, const u64 *fp, const int *fe, u64 cur) {
    if (k == nf) {
        if (ndivs >= DIVMAX) { fprintf(stderr, "divisor overflow\n"); exit(2); }
        divs[ndivs++] = cur;
        return;
    }
    u64 v = cur;
    for (int e = 0; e <= 2 * fe[k]; e++) {
        gen_divs(k + 1, nf, fp, fe, v);
        v *= fp[k];
    }
}

static void sieve(void) {
    comp = calloc(N + 1, 1);
    if (!comp) { perror("calloc"); exit(2); }
    comp[0] = comp[1] = 1;
    for (u64 i = 2; i * i <= N; i++)
        if (!comp[i])
            for (u64 j = i * i; j <= N; j += i) comp[j] = 1;
    nprimes = 0;
    for (u64 i = 2; i <= N; i++) if (!comp[i]) nprimes++;
    primes = malloc(nprimes * sizeof(u32));
    if (!primes) { perror("malloc"); exit(2); }
    u64 k = 0;
    for (u64 i = 2; i <= N; i++) if (!comp[i]) primes[k++] = (u32)i;
}

/* factor x using the global prime list; x < N */
static int factor_x(u64 x, u64 *fp, int *fe) {
    int k = 0;
    for (u64 i = 0; i < nprimes; i++) {
        u64 q = primes[i];
        if (q * q > x) break;
        if (x % q == 0) {
            int e = 0;
            while (x % q == 0) { x /= q; e++; }
            fp[k] = q; fe[k] = e; k++;
        }
    }
    if (x > 1) { fp[k] = x; fe[k] = 1; k++; }
    return k;
}

static void print_u128(FILE *f, u128 v) {
    char buf[48];
    int i = 48;
    if (v == 0) { fputc('0', f); return; }
    while (v) { buf[--i] = (char)('0' + (int)(v % 10)); v /= 10; }
    fwrite(buf + i, 1, (size_t)(48 - i), f);
}

int main(int argc, char **argv) {
    const char *certpath = NULL, *statspath = NULL, *triplespath = NULL;
    u64 triples_max_p = 0;
    N = 0;
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "--N") && i + 1 < argc) N = strtoull(argv[++i], NULL, 10);
        else if (!strcmp(argv[i], "--cert") && i + 1 < argc) certpath = argv[++i];
        else if (!strcmp(argv[i], "--stats") && i + 1 < argc) statspath = argv[++i];
        else if (!strcmp(argv[i], "--triples") && i + 1 < argc) triplespath = argv[++i];
        else if (!strcmp(argv[i], "--triples-max-p") && i + 1 < argc) triples_max_p = strtoull(argv[++i], NULL, 10);
        else { fprintf(stderr, "unknown argument %s\n", argv[i]); return 2; }
    }
    if (!N || !certpath) {
        fprintf(stderr, "usage: %s --N <N> --cert <path> [--stats <path>] [--triples <path> --triples-max-p <P>]\n", argv[0]);
        return 2;
    }

    clock_t t0 = clock();
    sieve();
    fprintf(stderr, "sieve done: %" PRIu64 " primes <= %" PRIu64 " (%.1f s)\n",
            nprimes, N, (double)(clock() - t0) / CLOCKS_PER_SEC);

    u64 cap = nprimes / 4 + 16;
    u16 *rec_delta = malloc(cap * sizeof(u16));
    u64 *rec_y = malloc(cap * sizeof(u64));
    if (!rec_delta || !rec_y) { perror("malloc"); return 2; }

    FILE *triples = NULL;
    if (triplespath) {
        triples = fopen(triplespath, "w");
        if (!triples) { perror(triplespath); return 2; }
    }

    u64 count = 0, trials = 0;
    u64 maxdelta = 0, maxdelta_p = 0, maxy = 0, maxz_p = 0;
    u128 maxz = 0;
    u64 hist[64];
    memset(hist, 0, sizeof hist);

    for (u64 i = 0; i < nprimes; i++) {
        u64 p = primes[i];
        if (p % 24 != 1) continue;
        u64 x0 = p / 4 + 1;
        int found = 0;
        for (u64 x = x0; !found && 4 * x < 3 * p; x++) {
            trials++;
            u64 a = 4 * x - p;
            u128 b = (u128)p * x;
            u64 fp[32];
            int fe[32];
            int nf = factor_x(x, fp, fe);
            ndivs = 0;
            gen_divs(0, nf, fp, fe, 1);
            qsort(divs, (size_t)ndivs, sizeof(u64), cmp_u64);
            for (int di = 0; di < ndivs && !found; di++) {
                u128 e = divs[di];
                u128 pw = 1;
                for (int j = 0; j <= 2; j++, pw *= p) {
                    u128 d = e * pw;
                    if (d >= b) continue;
                    u128 s = b + d;
                    if (s % a) continue;
                    u128 y = s / a;
                    if (y <= x) continue;
                    u128 z = (b + (b * b) / d) / a;
                    if (z <= y) continue;
                    u128 lhs = 4 * (u128)x * y * z;
                    u128 rhs = (u128)p * ((u128)x * y + y * z + z * x);
                    if (lhs != rhs) {
                        fprintf(stderr, "INTERNAL CHECK FAILED p=%" PRIu64 " x=%" PRIu64 "\n", p, x);
                        return 3;
                    }
                    u64 delta = x - x0;
                    if (delta > 65535) {
                        fprintf(stderr, "delta overflow p=%" PRIu64 " delta=%" PRIu64 "\n", p, delta);
                        return 3;
                    }
                    if (count >= cap) { fprintf(stderr, "record overflow\n"); return 3; }
                    rec_delta[count] = (u16)delta;
                    rec_y[count] = (u64)y;
                    count++;
                    if (delta > maxdelta) { maxdelta = delta; maxdelta_p = p; }
                    if ((u64)y > maxy) maxy = (u64)y;
                    if (z > maxz) { maxz = z; maxz_p = p; }
                    hist[delta < 63 ? delta : 63]++;
                    if (triples && p <= triples_max_p) {
                        fprintf(triples, "%" PRIu64 " %" PRIu64 " ", p, x);
                        print_u128(triples, y);
                        fputc(' ', triples);
                        print_u128(triples, z);
                        fputc('\n', triples);
                    }
                    found = 1;
                    break;
                }
            }
        }
        if (!found) {
            fprintf(stderr, "NO WITNESS FOUND p=%" PRIu64 "\n", p);
            return 4;
        }
    }
    if (triples) fclose(triples);

    FILE *cert = fopen(certpath, "wb");
    if (!cert) { perror(certpath); return 2; }
    fprintf(cert, "ES242CERT v1\nN %" PRIu64 "\nCOUNT %" PRIu64 "\n", N, count);
    for (u64 i = 0; i < count; i++) {
        unsigned char buf[10];
        buf[0] = (unsigned char)(rec_delta[i] & 0xff);
        buf[1] = (unsigned char)(rec_delta[i] >> 8);
        for (int k = 0; k < 8; k++) buf[2 + k] = (unsigned char)((rec_y[i] >> (8 * k)) & 0xff);
        if (fwrite(buf, 1, 10, cert) != 10) { perror("fwrite"); return 2; }
    }
    if (fclose(cert)) { perror("fclose"); return 2; }

    double secs = (double)(clock() - t0) / CLOCKS_PER_SEC;
    FILE *st = statspath ? fopen(statspath, "w") : stdout;
    if (!st) { perror(statspath); return 2; }
    fprintf(st, "N %" PRIu64 "\n", N);
    fprintf(st, "primes_1mod24 %" PRIu64 "\n", count);
    fprintf(st, "x_trials %" PRIu64 "\n", trials);
    fprintf(st, "max_delta %" PRIu64 "\n", maxdelta);
    fprintf(st, "max_delta_p %" PRIu64 "\n", maxdelta_p);
    fprintf(st, "max_y %" PRIu64 "\n", maxy);
    fprintf(st, "max_z ");
    print_u128(st, maxz);
    fprintf(st, "\n");
    fprintf(st, "max_z_p %" PRIu64 "\n", maxz_p);
    fprintf(st, "cpu_seconds %.2f\n", secs);
    fprintf(st, "delta_histogram");
    for (int i = 0; i < 63; i++) fprintf(st, " %d:%" PRIu64, i, hist[i]);
    fprintf(st, " 63+:%" PRIu64 "\n", hist[63]);
    if (statspath) fclose(st);

    free(comp); free(primes); free(rec_delta); free(rec_y);
    return 0;
}
