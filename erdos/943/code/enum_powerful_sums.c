/* enum_powerful_sums.c
 * Enumerate powerful numbers up to X and count unordered pairs a<=b with a+b=n.
 * Output: powerful numbers list, record maxima, summary.
 * Usage: ./enum_powerful_sums X outdir
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>
#include <stdint.h>

static int is_squarefree(long long n) {
    if (n <= 1) return 1;
    for (long long p = 2; p * p <= n; p++) {
        if (n % p == 0) {
            n /= p;
            if (n % p == 0) return 0;
        }
    }
    return 1;
}

static int cmp_ll(const void*a,const void*b){ long long x=*(const long long*)a; long long y=*(const long long*)b; return (x>y)-(x<y); }
int main(int argc, char **argv) {
    long long X = atoll(argv[1]);
    const char *outdir = argv[2];
    char path[4096];

    clock_t t0 = clock();

    /* enumerate squarefree b up to cbrt(X) */
    long long cb = (long long)cbrt((double)X) + 2;
    /* collect b squarefree */
    /* first count powerful numbers to size array */
    /* We'll collect into dynamic array */
    size_t cap = 1<<16, nump = 0;
    long long *P = malloc(cap * sizeof(long long));
    if (!P) { perror("malloc P"); return 1; }

    for (long long b = 1; b <= cb; b++) {
        if (!is_squarefree(b)) continue;
        long long b3 = b*b*b;
        if (b3 > X) continue;
        long long maxa = (long long)sqrt((double)(X / b3));
        /* adjust */
        while ((maxa+1)*(maxa+1)*b3 <= X) maxa++;
        while (maxa*maxa*b3 > X) maxa--;
        for (long long a = 1; a <= maxa; a++) {
            long long n = a*a*b3;
            if (n < 1 || n > X) continue;
            if (nump == cap) {
                cap *= 2;
                P = realloc(P, cap * sizeof(long long));
                if (!P) { perror("realloc P"); return 1; }
            }
            P[nump++] = n;
        }
        /* b=1 includes a^2; also include? a=0? powerful includes 0? We count positive powerful numbers. 0 not powerful positive. skip 0. */
    }
    /* sort P */
    /* simple qsort */
    qsort(P, nump, sizeof(long long), cmp_ll);
    /* dedup (should be none) */
    size_t m = 0;
    for (size_t i = 0; i < nump; i++) {
        if (i == 0 || P[i] != P[i-1]) P[m++] = P[i];
    }
    nump = m;

    /* allocate r counts as uint16 */
    /* X+1 entries */
    if (X + 1 > (long long)(SIZE_MAX / sizeof(uint16_t))) { fprintf(stderr,"too big\n"); return 1; }
    uint16_t *r = calloc((size_t)X + 1, sizeof(uint16_t));
    if (!r) { perror("calloc r"); return 1; }

    clock_t t1 = clock();

    /* count unordered pairs */
    for (size_t i = 0; i < nump; i++) {
        long long a = P[i];
        for (size_t j = i; j < nump; j++) {
            long long s = a + P[j];
            if (s > X) break; /* since P sorted, further j larger */
            r[s]++;
        }
    }

    clock_t t2 = clock();

    /* scan records */
    long long maxr = 0;
    long long argmax = 0;
    long long running = 0;
    /* write records file */
    snprintf(path, sizeof(path), "%s/records.csv", outdir);
    FILE *fr = fopen(path, "w");
    if (!fr) { perror("fopen records"); return 1; }
    fprintf(fr, "n,r(n)\n");
    /* running maximum over n from 1..X (record when r[n] > running) */
    for (long long n = 1; n <= X; n++) {
        if (r[n] > running) {
            running = r[n];
            fprintf(fr, "%lld,%u\n", n, r[n]);
            if (r[n] > maxr) { maxr = r[n]; argmax = n; }
        }
    }
    /* ensure maxr/argmax correct (running max last is max) */
    /* recompute max just in case */
    maxr = 0; argmax = 0;
    for (long long n = 1; n <= X; n++) {
        if (r[n] > maxr) { maxr = r[n]; argmax = n; }
    }
    fclose(fr);

    /* write powerful numbers */
    snprintf(path, sizeof(path), "%s/powerful_numbers.txt", outdir);
    FILE *fp = fopen(path, "w");
    if (!fp) { perror("fopen powerful"); return 1; }
    for (size_t i = 0; i < nump; i++) fprintf(fp, "%lld\n", P[i]);
    fclose(fp);

    /* summary */
    snprintf(path, sizeof(path), "%s/summary.txt", outdir);
    FILE *fs = fopen(path, "w");
    if (!fs) { perror("fopen summary"); return 1; }
    fprintf(fs, "X=%lld\n", X);
    fprintf(fs, "num_powerful=%zu\n", nump);
    fprintf(fs, "max_r=%lld\n", maxr);
    fprintf(fs, "argmax_n=%lld\n", argmax);
    fprintf(fs, "enum_seconds=%.3f\n", (double)(t1-t0)/CLOCKS_PER_SEC);
    fprintf(fs, "count_seconds=%.3f\n", (double)(t2-t1)/CLOCKS_PER_SEC);
    fprintf(fs, "total_seconds=%.3f\n", (double)(clock()-t0)/CLOCKS_PER_SEC);
    fclose(fs);

    free(r);
    free(P);
    return 0;
}
