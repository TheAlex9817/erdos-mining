/* Exact census of unordered representations n = a^4+b^4+c^4+d^4,
 * 1 <= a <= b <= c <= d, n <= N.
 *
 * Method: enumerate all unordered quadruples once, pack each sum with its
 * permutation weight w = 24 / prod(mult!), LSD radix-sort chunks, then
 * k-way merge by sum to obtain the exact representation count u(n) and
 * ordered count o(n) for every represented n.
 *
 * Writes:
 *   <prefix>_records.txt            record events, first exact counts,
 *                                   checkpoints, final summary, histogram.
 *   <prefix>_candidates_u_ge_8.txt  all n with u(n) >= 8: "n u o"
 *   <prefix>_candidates_1e10.txt    the same restricted to n <= 1e10
 *   <prefix>_hist_5e8.txt           checkpoint histogram at n <= 5e8
 *   <prefix>_hist_1e9.txt           checkpoint histogram at n <= 1e9
 *   <prefix>_hist_1e10.txt          checkpoint histogram at n <= 1e10
 *
 * Single-threaded, exact 64-bit integer arithmetic, no floating point.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <stdarg.h>

#define ENTRIES_PER_CHUNK 12000000u   /* 96,000,000 bytes per chunk file */
#define READ_BUF_ENTRIES  (1u << 14)  /* 128 KiB per merge reader */

static FILE *g_rec = NULL;
static void emit(const char *fmt, ...) {
    va_list ap;
    va_start(ap, fmt);
    vprintf(fmt, ap);
    va_end(ap);
    if (g_rec) {
        va_start(ap, fmt);
        vfprintf(g_rec, fmt, ap);
        va_end(ap);
    }
    fflush(stdout);
}

static uint64_t *radix_sort(uint64_t *a, uint64_t *b, size_t n) {
    static size_t cnt[65536];
    uint64_t *src = a, *dst = b;
    /* key = (sum << 6) | weight; for N <= 2^42 the key fits in 48 bits.
       Three 16-bit passes suffice and leave the result in 'b' (odd passes). */
    for (int pass = 0; pass < 3; pass++) {
        memset(cnt, 0, sizeof cnt);
        int sh = pass * 16;
        for (size_t i = 0; i < n; i++) cnt[(src[i] >> sh) & 0xffffu]++;
        size_t acc = 0;
        for (int i = 0; i < 65536; i++) {
            size_t c = cnt[i];
            cnt[i] = acc;
            acc += c;
        }
        for (size_t i = 0; i < n; i++) {
            uint64_t v = src[i];
            dst[cnt[(v >> sh) & 0xffffu]++] = v;
        }
        uint64_t *t = src; src = dst; dst = t;
    }
    return src;
}

typedef struct {
    FILE *f;
    uint64_t *buf;
    size_t len, pos;
    uint64_t cur;
    int alive;
} Reader;

static int reader_advance(Reader *r) {
    if (r->pos < r->len) {
        r->cur = r->buf[r->pos++];
        return 1;
    }
    r->len = fread(r->buf, sizeof(uint64_t), READ_BUF_ENTRIES, r->f);
    r->pos = 0;
    if (r->len == 0) return 0;
    r->cur = r->buf[r->pos++];
    return 1;
}

static Reader *g_rds;
static void heap_sift_down(int *heap, int hn, int j) {
    for (;;) {
        int l = 2 * j + 1, r = l + 1, m = j;
        if (l < hn && g_rds[heap[l]].cur < g_rds[heap[m]].cur) m = l;
        if (r < hn && g_rds[heap[r]].cur < g_rds[heap[m]].cur) m = r;
        if (m == j) break;
        int t = heap[j]; heap[j] = heap[m]; heap[m] = t;
        j = m;
    }
}

static void hist_write(const char *prefix, const char *label,
                       const unsigned long long *hist, int maxu) {
    char path[1024];
    snprintf(path, sizeof path, "%s_hist_%s.txt", prefix, label);
    FILE *f = fopen(path, "w");
    if (!f) { perror(path); exit(1); }
    for (int u = 1; u <= maxu; u++)
        if (hist[u]) fprintf(f, "%d %llu\n", u, hist[u]);
    fclose(f);
}

int main(int argc, char **argv) {
    if (argc != 4 && argc != 5) {
        fprintf(stderr, "usage: %s N scratch_dir out_prefix [genonly]\n", argv[0]);
        return 2;
    }
    int genonly = (argc == 5 && strcmp(argv[4], "genonly") == 0);
    long long N = atoll(argv[1]);
    const char *scratch = argv[2];
    const char *prefix = argv[3];
    if (N <= 0 || N > 200000000000LL) {
        fprintf(stderr, "N out of supported range (key must fit 48 bits)\n");
        return 2;
    }

    if (!genonly) {
        char rpath[1024];
        snprintf(rpath, sizeof rpath, "%s_records.txt", prefix);
        g_rec = fopen(rpath, "w");
        if (!g_rec) { perror(rpath); return 1; }
    }

    uint64_t *buf = malloc((size_t)ENTRIES_PER_CHUNK * sizeof(uint64_t));
    uint64_t *aux = malloc((size_t)ENTRIES_PER_CHUNK * sizeof(uint64_t));
    if (!buf || !aux) { fprintf(stderr, "alloc failed\n"); return 1; }

    int amax = 1;
    while (1) {
        long long x = (long long)(amax + 1);
        long long p4 = x * x * x * x;
        if (p4 > N) break;
        amax++;
    }
    long long pw[4096];
    for (int a = 1; a <= amax; a++) {
        long long a2 = (long long)a * a;
        pw[a] = a2 * a2;
    }

    size_t fill = 0;
    int nchunk = 0;
    unsigned long long total = 0;
    char cpath[1024];
    for (int a = 1; a <= amax; a++) {
        long long pa = pw[a];
        if (4 * pa > N) break;
        for (int b = a; b <= amax; b++) {
            long long s2 = pa + pw[b];
            if (s2 + 2 * pw[b] > N) break;
            for (int c = b; c <= amax; c++) {
                long long s3 = s2 + pw[c];
                if (s3 + pw[c] > N) break;
                for (int d = c; d <= amax; d++) {
                    long long s = s3 + pw[d];
                    if (s > N) break;
                    int w;
                    if (a == d) w = 1;
                    else if (a == c || b == d) w = 4;
                    else if (a == b && c == d) w = 6;
                    else if (a == b || b == c || c == d) w = 12;
                    else w = 24;
                    buf[fill++] = ((uint64_t)s << 6) | (uint64_t)w;
                    total++;
                    if (fill == ENTRIES_PER_CHUNK) {
                        uint64_t *sorted = radix_sort(buf, aux, fill);
                        snprintf(cpath, sizeof cpath, "%s/chunk%05d.bin", scratch, nchunk);
                        FILE *f = fopen(cpath, "wb");
                        if (!f) { perror(cpath); return 1; }
                        if (fwrite(sorted, sizeof(uint64_t), fill, f) != fill) {
                            fprintf(stderr, "write failed\n"); return 1;
                        }
                        fclose(f);
                        nchunk++;
                        fill = 0;
                    }
                }
            }
        }
    }
    if (fill) {
        uint64_t *sorted = radix_sort(buf, aux, fill);
        snprintf(cpath, sizeof cpath, "%s/chunk%05d.bin", scratch, nchunk);
        FILE *f = fopen(cpath, "wb");
        if (!f) { perror(cpath); return 1; }
        if (fwrite(sorted, sizeof(uint64_t), fill, f) != fill) {
            fprintf(stderr, "write failed\n"); return 1;
        }
        fclose(f);
        nchunk++;
        fill = 0;
    }
    free(buf); free(aux);

    emit("N=%lld amax=%d quadruples=%llu chunks=%d\n", N, amax, total, nchunk);
    if (genonly) return 0;

    Reader *rds = calloc((size_t)nchunk, sizeof(Reader));
    int *heap = malloc((size_t)nchunk * sizeof(int));
    if (!rds || !heap) { fprintf(stderr, "alloc failed\n"); return 1; }
    g_rds = rds;
    int hn = 0;
    for (int i = 0; i < nchunk; i++) {
        snprintf(cpath, sizeof cpath, "%s/chunk%05d.bin", scratch, i);
        rds[i].f = fopen(cpath, "rb");
        if (!rds[i].f) { perror(cpath); return 1; }
        rds[i].buf = malloc((size_t)READ_BUF_ENTRIES * sizeof(uint64_t));
        if (!rds[i].buf) { fprintf(stderr, "alloc failed\n"); return 1; }
        rds[i].len = rds[i].pos = 0;
        rds[i].alive = reader_advance(&rds[i]);
        if (rds[i].alive) heap[hn++] = i;
    }
    for (int i = hn / 2 - 1; i >= 0; i--) heap_sift_down(heap, hn, i);

    /* Checkpoints at the pair-verifier bound and at the prior frontier. */
    const int NCPS = 3;
    long long cps[3] = {500000000LL, 1000000000LL, 10000000000LL};
    const char *cp_label[3] = {"5e8", "1e9", "1e10"};
    int cpi = 0;

    unsigned long long hist[256];
    memset(hist, 0, sizeof hist);
    long long first_exact[256];
    memset(first_exact, 0, sizeof first_exact);
    int maxu = 0;
    unsigned long long entries = 0, ordered_total = 0, distinct = 0;
    int bestU = 0, bestO = 0;

    char candpath[1024], cand10path[1024];
    snprintf(candpath, sizeof candpath, "%s_candidates_u_ge_8.txt", prefix);
    snprintf(cand10path, sizeof cand10path, "%s_candidates_1e10.txt", prefix);
    FILE *fcand = fopen(candpath, "w");
    FILE *fcand10 = fopen(cand10path, "w");
    if (!fcand || !fcand10) { perror("candidates open"); return 1; }

    while (hn > 0) {
        long long s = (long long)(rds[heap[0]].cur >> 6);

        while (cpi < NCPS && s > cps[cpi]) {
            emit("CHECKPOINT_%s distinct=%llu entries=%llu ordered=%llu best_unordered=%d best_ordered=%d max_u=%d\n",
                 cp_label[cpi], distinct, entries, ordered_total, bestU, bestO, maxu);
            hist_write(prefix, cp_label[cpi], hist, maxu);
            cpi++;
        }

        int u = 0;
        unsigned long long ord = 0;
        while (hn > 0 && (long long)(rds[heap[0]].cur >> 6) == s) {
            int idx = heap[0];
            uint64_t key = rds[idx].cur;
            u++;
            ord += (unsigned)(key & 63u);
            if (reader_advance(&rds[idx])) {
                heap_sift_down(heap, hn, 0);
            } else {
                rds[idx].alive = 0;
                heap[0] = heap[--hn];
                if (hn > 0) heap_sift_down(heap, hn, 0);
            }
        }

        if (u >= 256) {
            fprintf(stderr, "u>=256 at n=%lld, histogram too small\n", s);
            return 1;
        }
        distinct++;
        entries += (unsigned)u;
        ordered_total += ord;
        hist[u]++;
        if (u > maxu) maxu = u;
        if (first_exact[u] == 0) {
            first_exact[u] = s;
            emit("FIRST_EXACT u=%d n=%lld ordered=%llu\n", u, s, ord);
        }
        if (u > bestU) {
            bestU = u;
            emit("RECORD_UNORDERED u=%d n=%lld ordered=%llu\n", u, s, ord);
        }
        if ((int)ord > bestO) {
            bestO = (int)ord;
            emit("RECORD_ORDERED o=%llu n=%lld unordered=%d\n", ord, s, u);
        }
        if (u >= 8) {
            fprintf(fcand, "%lld %d %llu\n", s, u, ord);
            if (s <= 10000000000LL)
                fprintf(fcand10, "%lld %d %llu\n", s, u, ord);
        }
    }
    fclose(fcand);
    fclose(fcand10);

    while (cpi < NCPS) {
        emit("CHECKPOINT_%s distinct=%llu entries=%llu ordered=%llu best_unordered=%d best_ordered=%d max_u=%d\n",
             cp_label[cpi], distinct, entries, ordered_total, bestU, bestO, maxu);
        hist_write(prefix, cp_label[cpi], hist, maxu);
        cpi++;
    }

    unsigned long long hsum = 0, weighted = 0;
    for (int u = 1; u < 256; u++) {
        if (hist[u]) {
            hsum += hist[u];
            weighted += (unsigned long long)u * hist[u];
        }
    }
    emit("HISTOGRAM\n");
    for (int u = 1; u < 256; u++)
        if (hist[u]) emit("HIST %d %llu\n", u, hist[u]);
    emit("FINAL N=%lld quadruples=%llu entries=%llu distinct=%llu ordered=%llu best_unordered=%d best_ordered=%d max_u=%d hist_sum_distinct=%llu hist_weighted_entries=%llu checks_ok=%d\n",
         N, total, entries, distinct, ordered_total, bestU, bestO, maxu,
         hsum, weighted,
         (hsum == distinct && weighted == entries && entries == total && hsum == distinct));

    for (int i = 0; i < nchunk; i++) {
        if (rds[i].f) fclose(rds[i].f);
        free(rds[i].buf);
        snprintf(cpath, sizeof cpath, "%s/chunk%05d.bin", scratch, i);
        remove(cpath);
    }
    free(rds); free(heap);
    fclose(g_rec);
    return 0;
}
