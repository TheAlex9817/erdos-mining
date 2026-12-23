/*
 * count242.c -- exact solution counts for the Erdős–Straus equation.
 *
 * For every n in [3, N] compute
 *
 *     f(n) = # { (x,y,z) : 0 < x < y < z, 4/n = 1/x + 1/y + 1/z }
 *
 * (OEIS A073101) and the lexicographically first solution (smallest x,
 * then smallest y), exactly, with integer arithmetic only.
 *
 * Method.  For x with n/4 < x < 3n/4 put a = 4x - n, b = n x.  Then
 *     1/y + 1/z = a/b  <=>  (a y - b)(a z - b) = b^2 .
 * Every divisor d of b^2 with d < b, a | (b + d) and a | (b + b^2/d)
 * gives a solution y = (b+d)/a, z = (b + b^2/d)/a with y < z, counted
 * once; y > x is checked too.  b^2 is kept in 128 bits.
 *
 * Build:
 *   gcc -O2 -march=native -std=c11 -o count242 count242.c
 *
 * Usage:
 *   ./count242 --N 2000 --out counts_242.txt
 *
 * Output: one line per n:  n f(n) first_x first_y first_z
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <inttypes.h>

typedef unsigned __int128 u128;
typedef uint64_t u64;
typedef uint32_t u32;

static u64 N;
static u32 *primes;
static u64 nprimes;

#define DIVMAX 400000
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

static void sieve(u64 lim) {
    unsigned char *comp = calloc(lim + 1, 1);
    if (!comp) { perror("calloc"); exit(2); }
    comp[0] = comp[1] = 1;
    for (u64 i = 2; i * i <= lim; i++)
        if (!comp[i])
            for (u64 j = i * i; j <= lim; j += i) comp[j] = 1;
    nprimes = 0;
    for (u64 i = 2; i <= lim; i++) if (!comp[i]) nprimes++;
    primes = malloc(nprimes * sizeof(u32));
    u64 k = 0;
    for (u64 i = 2; i <= lim; i++) if (!comp[i]) primes[k++] = (u32)i;
    free(comp);
}

/* factor b (b >= 1) with primes <= sqrt(b) available */
static int factor(u64 b, u64 *fp, int *fe) {
    int k = 0;
    for (u64 i = 0; i < nprimes; i++) {
        u64 q = primes[i];
        if (q * q > b) break;
        if (b % q == 0) {
            int e = 0;
            while (b % q == 0) { b /= q; e++; }
            fp[k] = q; fe[k] = e; k++;
        }
    }
    if (b > 1) { fp[k] = b; fe[k] = 1; k++; }
    return k;
}

int main(int argc, char **argv) {
    const char *outpath = NULL;
    N = 0;
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "--N") && i + 1 < argc) N = strtoull(argv[++i], NULL, 10);
        else if (!strcmp(argv[i], "--out") && i + 1 < argc) outpath = argv[++i];
        else { fprintf(stderr, "unknown argument %s\n", argv[i]); return 2; }
    }
    if (!N || !outpath) { fprintf(stderr, "usage: %s --N <N> --out <path>\n", argv[0]); return 2; }
    /* b = n*x < 3N^2/4 is kept in 64 bits, and b^2 must fit too: N <= 70000. */
    if (N > 70000) { fprintf(stderr, "N too large for the 64-bit b^2 path\n"); return 2; }

    u64 lim = (u64)(0.87 * (double)N) + 100;
    sieve(lim);

    FILE *out = fopen(outpath, "w");
    if (!out) { perror(outpath); return 2; }

    for (u64 n = 3; n <= N; n++) {
        u64 cnt = 0, fx = 0, fy = 0, fz = 0;
        for (u64 x = n / 4 + 1; 4 * x < 3 * n; x++) {
            u64 a = 4 * x - n;
            u64 b = n * x;
            u64 fp[32];
            int fe[32];
            int nf = factor(b, fp, fe);
            ndivs = 0;
            gen_divs(0, nf, fp, fe, 1);
            qsort(divs, (size_t)ndivs, sizeof(u64), cmp_u64);
            for (int di = 0; di < ndivs; di++) {
                u64 d = divs[di];
                if (d >= b) continue;
                u64 s = b + d;
                if (s % a) continue;
                u64 y = s / a;
                if (y <= x) continue;
                u64 zn = b * b / d + b;
                if (zn % a) continue;
                u64 z = zn / a;
                if (z <= y) continue;
                cnt++;
                if (cnt == 1) { fx = x; fy = y; fz = z; }
            }
        }
        fprintf(out, "%" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 "\n",
                n, cnt, fx, fy, fz);
    }
    fclose(out);
    free(primes);
    return 0;
}
