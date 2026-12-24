/*
 * Exact census for Erdos problem #770 / OEIS A263647:
 *   n <= N with gcd(2^n - 1, 3^n - 1) == 1  (equivalently h(n) = 3).
 *
 * Method: exact big-integer GCD via libgmp, with exact divisibility pruning.
 * If d is bad (gcd(2^d-1, 3^d-1) > 1) and d | n then n is bad, because
 * 2^d-1 | 2^n-1 and 3^d-1 | 3^n-1.  A table of all minimal bad d <= B
 * (computed exactly in Python, see code/minimal_bad.py) is used to reject
 * multiples without big-integer work; every surviving n is tested by an
 * exact GMP mpz_gcd(2^n-1, 3^n-1).  No heuristic or probabilistic test.
 *
 * GMP's C header is not installed on this host, so the small subset of the
 * documented mpz ABI is declared explicitly and linked against libgmp.so.10.
 */
#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
#include <pthread.h>

typedef struct { int _mp_alloc; int _mp_size; unsigned long *_mp_d; } __mpz_struct;
typedef __mpz_struct mpz_t[1];

extern void __gmpz_init(mpz_t);
extern void __gmpz_clear(mpz_t);
extern void __gmpz_ui_pow_ui(mpz_t, unsigned long, unsigned long);
extern void __gmpz_sub_ui(mpz_t, const mpz_t, unsigned long);
extern void __gmpz_gcd(mpz_t, const mpz_t, const mpz_t);
extern int  __gmpz_cmp_ui(const mpz_t, unsigned long);
extern int  __gmpz_fits_ulong_p(const mpz_t);
extern unsigned long __gmpz_get_ui(const mpz_t);
extern size_t __gmpz_sizeinbase(const mpz_t, int);

#define mpz_init __gmpz_init
#define mpz_clear __gmpz_clear
#define mpz_ui_pow_ui __gmpz_ui_pow_ui
#define mpz_sub_ui __gmpz_sub_ui
#define mpz_gcd __gmpz_gcd
#define mpz_cmp_ui __gmpz_cmp_ui
#define mpz_fits_ulong_p __gmpz_fits_ulong_p
#define mpz_get_ui __gmpz_get_ui
#define mpz_sizeinbase __gmpz_sizeinbase

static int N, B, ndiv;
static int *divs;             /* minimal bad divisors <= B */
static unsigned char *status; /* 1 = good (gcd=1), 0 = bad, 2 = pruned bad */
static uint64_t *gcd_small;   /* exact gcd when it fits in u64, else 0 */
static unsigned int *gcd_bits;/* bit length of exact gcd for exact-tested bad n */
static int *new_minimal;      /* bad n not divisible by any divs[] (minimal bad > B) */
static int *n_new_minimal;

typedef struct { int id, lo, hi; long exact, pruned, good; int local_min; } worker_arg;

static void *worker(void *p) {
    worker_arg *w = (worker_arg *)p;
    mpz_t a, b, g;
    mpz_init(a); mpz_init(b); mpz_init(g);
    int *local = (int *)malloc(sizeof(int) * (size_t)(w->hi - w->lo + 2));
    int nl = 0;
    for (int n = w->lo; n <= w->hi; n++) {
        int pruned = 0;
        for (int i = 0; i < ndiv; i++) {
            if (n % divs[i] == 0) { pruned = 1; break; }
        }
        if (pruned) {
            status[n] = 2;
            w->pruned++;
            continue;
        }
        w->exact++;
        mpz_ui_pow_ui(a, 2, (unsigned long)n);
        mpz_sub_ui(a, a, 1);
        mpz_ui_pow_ui(b, 3, (unsigned long)n);
        mpz_sub_ui(b, b, 1);
        mpz_gcd(g, a, b);
        if (mpz_cmp_ui(g, 1) == 0) {
            status[n] = 1;
            w->good++;
        } else {
            status[n] = 0;
            gcd_bits[n] = (unsigned int)mpz_sizeinbase(g, 2);
            if (mpz_fits_ulong_p(g)) gcd_small[n] = (uint64_t)mpz_get_ui(g);
            local[nl++] = n;
        }
    }
    mpz_clear(a); mpz_clear(b); mpz_clear(g);
    w->local_min = nl;
    /* store list at end into global buffer under sequential merge */
    free(local);
    return NULL;
}

/* Second pass: collect minimal bad divisors > B from status[] directly. */
static void collect_minimal(const char *path) {
    FILE *f = fopen(path, "w");
    if (!f) { perror(path); exit(1); }
    for (int i = 0; i < ndiv; i++) fprintf(f, "%d\n", divs[i]);
    int cnt = ndiv;
    for (int n = B + 1; n <= N; n++) {
        if (status[n] == 0) { /* exact-tested bad, hence not divisible by smaller bad d */
            fprintf(f, "%d\n", n);
            cnt++;
        }
    }
    fclose(f);
    fprintf(stderr, "minimal bad divisors <= %d: %d\n", N, cnt);
}

static double now(void) {
    struct timespec ts; clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec + 1e-9 * ts.tv_nsec;
}

int main(int argc, char **argv) {
    if (argc < 6) {
        fprintf(stderr, "usage: %s N B divfile outdir nthreads\n", argv[0]);
        return 2;
    }
    N = atoi(argv[1]); B = atoi(argv[2]);
    const char *divfile = argv[3], *outdir = argv[4];
    int nthreads = atoi(argv[5]);
    if (nthreads < 1 || nthreads > 4) nthreads = 2;

    divs = (int *)malloc(sizeof(int) * 4096);
    FILE *f = fopen(divfile, "r");
    if (!f) { perror(divfile); return 1; }
    ndiv = 0;
    while (fscanf(f, "%d", &divs[ndiv]) == 1) ndiv++;
    fclose(f);
    for (int i = 0; i < ndiv; i++) if (divs[i] > B || divs[i] < 1) { fprintf(stderr,"bad divisor table\n"); return 1; }

    status = (unsigned char *)calloc((size_t)N + 1, 1);
    gcd_small = (uint64_t *)calloc((size_t)N + 1, sizeof(uint64_t));
    gcd_bits = (unsigned int *)calloc((size_t)N + 1, sizeof(unsigned int));
    if (!status || !gcd_small || !gcd_bits) { fprintf(stderr,"OOM\n"); return 1; }

    double t0 = now();
    pthread_t th[4]; worker_arg args[4];
    int chunk = (N + nthreads - 1) / nthreads;
    for (int i = 0; i < nthreads; i++) {
        args[i].id = i;
        args[i].lo = i * chunk + 1;
        args[i].hi = (i + 1) * chunk;
        if (args[i].hi > N) args[i].hi = N;
        if (args[i].lo > N) args[i].lo = N + 1;
        args[i].exact = args[i].pruned = args[i].good = 0;
        if (pthread_create(&th[i], NULL, worker, &args[i])) { perror("pthread_create"); return 1; }
    }
    long exact = 0, pruned = 0, good = 0;
    for (int i = 0; i < nthreads; i++) {
        pthread_join(th[i], NULL);
        exact += args[i].exact; pruned += args[i].pruned; good += args[i].good;
        fprintf(stderr, "thread %d: n=%d..%d exact=%ld pruned=%ld good=%ld\n",
                i, args[i].lo, args[i].hi, args[i].exact, args[i].pruned, args[i].good);
    }
    double dt = now() - t0;
    fprintf(stderr, "N=%d exact_gcds=%ld pruned=%ld good=%ld time=%.2fs\n", N, exact, pruned, good, dt);

    char path[1024];
    snprintf(path, sizeof path, "%s/good_n.txt", outdir);
    FILE *fg = fopen(path, "w");
    if (!fg) { perror(path); return 1; }
    long cnt_good = 0; uint64_t sum_good = 0;
    for (int n = 1; n <= N; n++) {
        if (status[n] == 1) { fprintf(fg, "%d\n", n); cnt_good++; sum_good += (uint64_t)n; }
    }
    fclose(fg);

    /* status digest: FNV-1a 64-bit over status[1..N] */
    uint64_t h = 14695981039346656037ULL;
    for (int n = 1; n <= N; n++) { h ^= status[n]; h *= 1099511628211ULL; }

    snprintf(path, sizeof path, "%s/summary.txt", outdir);
    FILE *fs = fopen(path, "w");
    if (!fs) { perror(path); return 1; }
    fprintf(fs, "N %d\n", N);
    fprintf(fs, "B %d\n", B);
    fprintf(fs, "pruning_divisors %d\n", ndiv);
    fprintf(fs, "exact_gcds %ld\n", exact);
    fprintf(fs, "pruned_multiples %ld\n", pruned);
    fprintf(fs, "good_count %ld\n", cnt_good);
    fprintf(fs, "bad_count %ld\n", (long)N - cnt_good);
    fprintf(fs, "sum_good %llu\n", (unsigned long long)sum_good);
    fprintf(fs, "status_fnv1a64 %016llx\n", (unsigned long long)h);
    fprintf(fs, "elapsed_seconds %.3f\n", dt);
    fprintf(fs, "threads %d\n", nthreads);
    int checkpoints[] = {100, 1000, 10000, 20000, 24898, 30000, 50000, 100000, 150000, 200000, 250000, 300000, 400000, 500000, 1000000};
    long c = 0;
    int ci = 0;
    for (int n = 1; n <= N; n++) {
        if (status[n] == 1) c++;
        while (ci < (int)(sizeof(checkpoints)/sizeof(checkpoints[0])) && n == checkpoints[ci]) {
            fprintf(fs, "checkpoint %d %ld\n", checkpoints[ci], c);
            ci++;
        }
    }
    fclose(fs);

    snprintf(path, sizeof path, "%s/minimal_bad_divisors.txt", outdir);
    collect_minimal(path);

    snprintf(path, sizeof path, "%s/exact_bad_gcd.tsv", outdir);
    FILE *fb = fopen(path, "w");
    if (!fb) { perror(path); return 1; }
    fprintf(fb, "n\tgcd_bits\tgcd_if_u64\n");
    for (int n = 1; n <= N; n++) {
        if (status[n] == 0) fprintf(fb, "%d\t%u\t%llu\n", n, gcd_bits[n], (unsigned long long)gcd_small[n]);
    }
    fclose(fb);

    snprintf(path, sizeof path, "%s/status.bin", outdir);
    FILE *fst = fopen(path, "wb");
    if (!fst) { perror(path); return 1; }
    fwrite(status + 1, 1, (size_t)N, fst);
    fclose(fst);
    return 0;
}
