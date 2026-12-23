/*
 * search.c -- exact exhaustive search for runs of consecutive powerful numbers.
 *
 * A positive integer m is powerful iff p | m implies p^2 | m for every prime p.
 * Every powerful m has a unique representation m = a^2 * b^3 with b squarefree.
 * This program streams every powerful number <= LIMIT in increasing order by
 * merging the sorted lists L_b = { a^2 b^3 : 1 <= a <= floor(sqrt(LIMIT/b^3)) }
 * over all squarefree b <= floor(LIMIT^(1/3)), and scans the stream for runs of
 * consecutive values.
 *
 * Exact unsigned 64-bit arithmetic; requires LIMIT <= 10^19 (< 2^64 - 1).
 *
 * Usage:
 *   ./search LIMIT                       text report on stdout
 *   ./search LIMIT --stream              raw u64 little-endian stream on stdout,
 *                                        text report on stderr
 *   ./search LIMIT --pairs DIR           also write DIR/pairs_diff1.txt,
 *                                        DIR/pairs_diff2.txt and DIR/runs.txt
 *
 * Exit status 0 on success.
 */
#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <math.h>

typedef uint64_t u64;
typedef unsigned __int128 u128;

/* ---------------------------------------------------------------- exact roots */

static u64 isqrt_u64(u64 n)
{
    u64 r = (u64)sqrtl((long double)n);
    while ((u128)r * r > n) r--;
    while ((u128)(r + 1) * (r + 1) <= n) r++;
    return r;
}

static u64 icbrt_u64(u64 n)
{
    u64 r = (u64)cbrtl((long double)n);
    while ((u128)r * r * r > n) r--;
    while ((u128)(r + 1) * (r + 1) * (r + 1) <= n) r++;
    return r;
}

/* ---------------------------------------------------------------- min-heap */

typedef struct {
    u64 v;      /* current value a^2 b^3                */
    u64 b3;     /* b^3                                  */
    u64 a;      /* current a                            */
    u64 amax;   /* floor(sqrt(LIMIT / b^3))              */
} Node;

static Node *heap;
static size_t heap_n;

static inline int node_less(const Node *x, const Node *y)
{
    if (x->v != y->v) return x->v < y->v;
    if (x->b3 != y->b3) return x->b3 < y->b3;
    return x->a < y->a;
}

static void heap_push(Node x)
{
    size_t i = heap_n++;
    heap[i] = x;
    while (i > 0) {
        size_t p = (i - 1) / 2;
        if (!node_less(&heap[i], &heap[p])) break;
        Node t = heap[i]; heap[i] = heap[p]; heap[p] = t;
        i = p;
    }
}

static Node heap_pop(void)
{
    Node top = heap[0];
    heap[0] = heap[--heap_n];
    size_t i = 0;
    for (;;) {
        size_t l = 2 * i + 1, r = l + 1, m = i;
        if (l < heap_n && node_less(&heap[l], &heap[m])) m = l;
        if (r < heap_n && node_less(&heap[r], &heap[m])) m = r;
        if (m == i) break;
        Node t = heap[i]; heap[i] = heap[m]; heap[m] = t;
        i = m;
    }
    return top;
}

/* ---------------------------------------------------------------- helpers */

static double now_seconds(void)
{
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (double)ts.tv_sec + (double)ts.tv_nsec / 1e9;
}

static void put_dec(FILE *f, u64 n)
{
    char buf[24];
    int i = 0;
    if (n == 0) { fputc('0', f); return; }
    while (n) { buf[i++] = (char)('0' + n % 10); n /= 10; }
    while (i--) fputc(buf[i], f);
}

static void put_u64le(FILE *f, u64 v)
{
    unsigned char b[8];
    for (int i = 0; i < 8; i++) b[i] = (unsigned char)(v >> (8 * i));
    fwrite(b, 1, 8, f);
}

/* ---------------------------------------------------------------- main */

int main(int argc, char **argv)
{
    if (argc < 2) {
        fprintf(stderr, "usage: %s LIMIT [--stream] [--pairs DIR]\n", argv[0]);
        return 2;
    }
    u64 limit = strtoull(argv[1], NULL, 10);
    if (limit == 0 || limit > 10000000000000000000ULL) {
        fprintf(stderr, "error: LIMIT must be in [1, 10^19]\n");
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
    u64 bmax = icbrt_u64(limit);

    /* squarefree sieve for b <= bmax */
    unsigned char *sqfree = malloc(bmax + 1);
    if (!sqfree) { fprintf(stderr, "oom\n"); return 1; }
    memset(sqfree, 1, bmax + 1);
    sqfree[0] = 0;
    for (u64 p = 2; p * p <= bmax; p++) {
        u64 pp = p * p;
        for (u64 j = pp; j <= bmax; j += pp) sqfree[j] = 0;
    }

    size_t K = 0;
    u64 expected = 0;
    for (u64 b = 1; b <= bmax; b++) {
        if (!sqfree[b]) continue;
        K++;
        u64 b3 = b * b * b;
        expected += isqrt_u64(limit / b3);
    }

    fprintf(txt, "search: LIMIT=%llu (exact u64)\n", (unsigned long long)limit);
    fprintf(txt, "search: bmax=floor(LIMIT^(1/3))=%llu, squarefree kernels K=%zu\n",
            (unsigned long long)bmax, K);
    fprintf(txt, "search: representation m=a^2*b^3, b squarefree, unique\n");
    fprintf(txt, "search: expected number of powerful numbers (sum of list lengths): %llu\n",
            (unsigned long long)expected);

    heap = malloc((K + 1) * sizeof(Node));
    if (!heap) { fprintf(stderr, "oom\n"); return 1; }
    heap_n = 0;
    for (u64 b = 1; b <= bmax; b++) {
        if (!sqfree[b]) continue;
        u64 b3 = b * b * b;
        u64 amax = isqrt_u64(limit / b3);
        Node x = { b3, b3, 1, amax };
        heap_push(x);
    }

    FILE *f1 = NULL, *f2 = NULL, *fr = NULL;
    if (pairs_dir) {
        char path[4096];
        snprintf(path, sizeof path, "%s/pairs_diff1.txt", pairs_dir);
        f1 = fopen(path, "w");
        snprintf(path, sizeof path, "%s/pairs_diff2.txt", pairs_dir);
        f2 = fopen(path, "w");
        snprintf(path, sizeof path, "%s/runs.txt", pairs_dir);
        fr = fopen(path, "w");
        if (!f1 || !f2 || !fr) { fprintf(stderr, "cannot open pairs files\n"); return 1; }
    }

    u64 count = 0;
    u64 prev1 = 0;
    u64 run_start = 0, run_len = 0;
    u64 n_runs2 = 0, n_pairs2 = 0, n_triples = 0;
    u64 threshold = 10;
    int ckpt_exp = 1;

    while (heap_n > 0) {
        Node t = heap_pop();
        u64 v = t.v;

        if (count && v <= prev1) {
            fprintf(stderr, "error: stream not strictly increasing at %llu (prev %llu)\n",
                    (unsigned long long)v, (unsigned long long)prev1);
            return 1;
        }
        if (v > limit) {
            fprintf(stderr, "error: value %llu exceeds LIMIT\n", (unsigned long long)v);
            return 1;
        }

        /* Checkpoints: count of powerful numbers <= 10^k (values are
         * increasing, so when v > threshold nothing was emitted in
         * (threshold, v) and the current count is exact for threshold). */
        while (threshold < v) {
            fprintf(txt, "checkpoint 10^%d: count=%llu\n",
                    ckpt_exp, (unsigned long long)count);
            threshold *= 10;
            ckpt_exp++;
        }

        if (run_len > 0 && v == prev1 + 1) {
            run_len++;
        } else {
            if (run_len >= 2) {
                fprintf(txt, "run: start=%llu end=%llu len=%llu\n",
                        (unsigned long long)run_start, (unsigned long long)prev1,
                        (unsigned long long)run_len);
                if (fr) { put_dec(fr, run_start); fputc(' ', fr); put_dec(fr, prev1);
                          fputc(' ', fr); put_dec(fr, run_len); fputc('\n', fr); }
                if (run_len >= 3) n_triples += run_len - 2;
                n_runs2++;
            }
            run_start = v;
            run_len = 1;
        }
        if (prev1 != 0 && v == prev1 + 2) {
            fprintf(txt, "pair2: %llu %llu\n",
                    (unsigned long long)prev1, (unsigned long long)v);
            if (f2) { put_dec(f2, prev1); fputc(' ', f2); put_dec(f2, v); fputc('\n', f2); }
            n_pairs2++;
        } else if (prev1 != 0 && v == prev1 + 1 && f1) {
            put_dec(f1, prev1); fputc(' ', f1); put_dec(f1, v); fputc('\n', f1);
        }

        prev1 = v;
        count++;

        if (stream) put_u64le(stdout, v);

        if (t.a < t.amax) {
            t.a++;
            t.v = (u64)((u128)t.a * t.a * t.b3);
            heap_push(t);
        }

        if (v == threshold) {
            fprintf(txt, "checkpoint 10^%d: count=%llu\n",
                    ckpt_exp, (unsigned long long)count);
            threshold *= 10;
            ckpt_exp++;
        }
    }
    if (run_len >= 2) {
        fprintf(txt, "run: start=%llu end=%llu len=%llu\n",
                (unsigned long long)run_start, (unsigned long long)prev1,
                (unsigned long long)run_len);
        if (fr) { put_dec(fr, run_start); fputc(' ', fr); put_dec(fr, prev1);
                  fputc(' ', fr); put_dec(fr, run_len); fputc('\n', fr); }
        if (run_len >= 3) n_triples += run_len - 2;
        n_runs2++;
    }

    fflush(stdout);
    if (count != expected) {
        fprintf(stderr, "error: count %llu != expected %llu (merge is not a bijection)\n",
                (unsigned long long)count, (unsigned long long)expected);
        return 1;
    }
    fprintf(txt, "total powerful numbers <= LIMIT: %llu\n", (unsigned long long)count);
    fprintf(txt, "runs of length >=2: %llu\n", (unsigned long long)n_runs2);
    fprintf(txt, "pairs differing by 2: %llu\n", (unsigned long long)n_pairs2);
    if (n_triples == 0)
        fprintf(txt, "RESULT: no run of 3 consecutive powerful numbers <= LIMIT\n");
    else
        fprintf(txt, "RESULT: %llu triple(s) of consecutive powerful numbers <= LIMIT\n",
                (unsigned long long)n_triples);
    fprintf(txt, "elapsed: %.2f s\n", now_seconds() - t0);

    if (f1) fclose(f1);
    if (f2) fclose(f2);
    if (fr) fclose(fr);
    free(heap);
    free(sqfree);
    return n_triples ? 3 : 0;
}
