/* Fast merge / count stage for census4 chunk files.
 *
 * Input: sorted 8-byte key chunks from census4 (key=(sum<<6)|weight).
 * Algorithm: MSD bucket partition of the sorted chunks into <=256 bucket
 * files by key>>shift (all entries of a bucket fit in ~120 MB), then
 * radix-sort each bucket in memory and aggregate equal sums.  This avoids
 * a per-entry 236-way heap merge.
 *
 * Usage: merge_census chunk_dir nchunks N out_prefix
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <stdarg.h>
#include <sys/stat.h>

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
    if (argc != 5) {
        fprintf(stderr, "usage: %s chunk_dir nchunks N out_prefix\n", argv[0]);
        return 2;
    }
    const char *dir = argv[1];
    int nchunk = atoi(argv[2]);
    long long N = atoll(argv[3]);
    const char *prefix = argv[4];

    char rpath[1024], cpath[1024];
    snprintf(rpath, sizeof rpath, "%s_records.txt", prefix);
    g_rec = fopen(rpath, "w");
    if (!g_rec) { perror(rpath); return 1; }

    int amax = 1;
    while (1) {
        long long x = (long long)(amax + 1);
        long long x4 = x * x * x * x;
        if (x4 > N) break;
        amax++;
    }

    /* total entries from chunk sizes */
    unsigned long long total = 0;
    size_t max_entries = 0;
    for (int i = 0; i < nchunk; i++) {
        snprintf(cpath, sizeof cpath, "%s/chunk%05d.bin", dir, i);
        struct stat st;
        if (stat(cpath, &st) != 0) { perror(cpath); return 1; }
        if (st.st_size % 8 != 0) { fprintf(stderr, "bad chunk size %s\n", cpath); return 1; }
        size_t ne = (size_t)(st.st_size / 8);
        total += (unsigned long long)ne;
        if (ne > max_entries) max_entries = ne;
    }

    unsigned long long max_key = ((unsigned long long)N << 6) | 63ULL;
    int shift = 0;
    while ((max_key >> shift) > 255ULL) shift++;
    int nb = (int)(max_key >> shift) + 1;
    fprintf(stderr, "merge_census: chunks=%d total=%llu max_chunk=%zu shift=%d buckets=%d\n",
            nchunk, total, max_entries, shift, nb);

    FILE **bf = calloc((size_t)nb, sizeof(FILE *));
    if (!bf) { fprintf(stderr, "alloc failed\n"); return 1; }
    for (int b = 0; b < nb; b++) {
        snprintf(cpath, sizeof cpath, "%s/bucket%03d.bin", dir, b);
        bf[b] = fopen(cpath, "wb+");
        if (!bf[b]) { perror(cpath); return 1; }
        setvbuf(bf[b], NULL, _IOFBF, 1u << 16);
    }

    uint64_t *chunk = malloc(max_entries * sizeof(uint64_t));
    if (!chunk) { fprintf(stderr, "chunk alloc failed\n"); return 1; }
    for (int i = 0; i < nchunk; i++) {
        snprintf(cpath, sizeof cpath, "%s/chunk%05d.bin", dir, i);
        FILE *f = fopen(cpath, "rb");
        if (!f) { perror(cpath); return 1; }
        size_t n = fread(chunk, sizeof(uint64_t), max_entries, f);
        fclose(f);
        // nread could be less than max_entries (last chunk); compute from fread ok
        size_t start = 0;
        while (start < n) {
            int b = (int)(chunk[start] >> shift);
            if (b < 0 || b >= nb) { fprintf(stderr, "bad bucket %d\n", b); return 1; }
            unsigned long long bound = ((unsigned long long)(b + 1)) << shift;
            size_t lo = start + 1, hi = n;
            while (lo < hi) {
                size_t mid = lo + (hi - lo) / 2;
                if (chunk[mid] < bound) lo = mid + 1;
                else hi = mid;
            }
            if (fwrite(chunk + start, sizeof(uint64_t), lo - start, bf[b]) != lo - start) {
                fprintf(stderr, "bucket write failed\n"); return 1;
            }
            start = lo;
        }
    }
    free(chunk);
    for (int b = 0; b < nb; b++) fclose(bf[b]);
    free(bf);

    emit("N=%lld amax=%d quadruples=%llu chunks=%d\n", N, amax, total, nchunk);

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

    for (int b = 0; b < nb; b++) {
        snprintf(cpath, sizeof cpath, "%s/bucket%03d.bin", dir, b);
        struct stat st;
        if (stat(cpath, &st) != 0) { perror(cpath); return 1; }
        size_t n = (size_t)(st.st_size / 8);
        if (n == 0) { remove(cpath); continue; }
        uint64_t *a = malloc(n * sizeof(uint64_t));
        uint64_t *aux = malloc(n * sizeof(uint64_t));
        if (!a || !aux) { fprintf(stderr, "bucket sort alloc failed n=%zu\n", n); return 1; }
        FILE *f = fopen(cpath, "rb");
        if (!f) { perror(cpath); return 1; }
        if (fread(a, sizeof(uint64_t), n, f) != n) { fprintf(stderr, "bucket read failed\n"); return 1; }
        fclose(f);
        uint64_t *keys = radix_sort(a, aux, n);
        size_t i = 0;
        while (i < n) {
            long long s = (long long)(keys[i] >> 6);
            while (cpi < NCPS && s > cps[cpi]) {
                emit("CHECKPOINT_%s distinct=%llu entries=%llu ordered=%llu best_unordered=%d best_ordered=%d max_u=%d\n",
                     cp_label[cpi], distinct, entries, ordered_total, bestU, bestO, maxu);
                hist_write(prefix, cp_label[cpi], hist, maxu);
                cpi++;
            }
            int u = 0;
            unsigned long long ord = 0;
            while (i < n && (long long)(keys[i] >> 6) == s) {
                u++;
                ord += (unsigned)(keys[i] & 63u);
                i++;
            }
            if (u >= 256) { fprintf(stderr, "u>=256 at n=%lld\n", s); return 1; }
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
                if (s <= 10000000000LL) fprintf(fcand10, "%lld %d %llu\n", s, u, ord);
            }
        }
        free(a);
        free(aux);
        remove(cpath);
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
    emit("FINAL N=%lld quadruples=%llu entries=%llu distinct=%llu ordered=%llu "
         "best_unordered=%d best_ordered=%d max_u=%d hist_sum_distinct=%llu "
         "hist_weighted_entries=%llu checks_ok=%d\n",
         N, total, entries, distinct, ordered_total, bestU, bestO, maxu,
         hsum, weighted,
         (hsum == distinct && weighted == entries && entries == total));
    fclose(g_rec);
    if (!(hsum == distinct && weighted == entries && entries == total)) return 1;
    return 0;
}
