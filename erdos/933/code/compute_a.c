#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <pthread.h>
#include <time.h>

typedef struct { uint64_t n_start, n_end; FILE *out; uint64_t maxval; uint64_t maxidx; uint64_t count; } worker_t;

static inline uint64_t a_of(uint64_t n) {
    uint64_t m = n * (n + 1); /* n<=1e7 => m<=~1e14 fits */
    uint64_t v2 = 0, v3 = 0;
    uint64_t t = m;
    while ((t & 1ULL) == 0ULL) { t >>= 1; v2++; }
    while (t % 3ULL == 0ULL) { t /= 3ULL; v3++; }
    /* value = 2^v2 * 3^v3 */
    uint64_t val = 1ULL;
    /* multiply safely */
    for (uint64_t i = 0; i < v2; i++) val <<= 1; /* v2 small */
    for (uint64_t i = 0; i < v3; i++) val *= 3ULL;
    return val;
}

static void *worker(void *arg) {
    worker_t *w = (worker_t*)arg;
    /* seek position not needed; caller concatenates segments in order */
    uint64_t maxv = 0, maxi = 0;
    for (uint64_t n = w->n_start; n <= w->n_end; n++) {
        uint64_t v = a_of(n);
        if (fwrite(&v, sizeof(v), 1, w->out) != 1) { perror("fwrite"); exit(1); }
        if (v > maxv) { maxv = v; maxi = n; }
    }
    w->maxval = maxv; w->maxidx = maxi; w->count = w->n_end - w->n_start + 1;
    return NULL;
}

int main(int argc, char **argv) {
    if (argc < 4) {
        fprintf(stderr, "usage: %s N outpath threads(1|2)\n", argv[0]);
        return 2;
    }
    uint64_t N = strtoull(argv[1], NULL, 10);
    const char *outpath = argv[2];
    int threads = atoi(argv[3]);
    if (threads < 1 || threads > 2) threads = 1;
    /* split ranges */
    /* We'll create per-thread temp files then concatenate? Simpler: open output and have threads write to separate offsets? Use preallocated file and pwrite. */
    FILE *f = fopen(outpath, "wb");
    if (!f) { perror("fopen"); return 1; }
    /* preallocate */
    if (fseeko(f, (off_t)(N * sizeof(uint64_t)) - 1, SEEK_SET) != 0) { perror("seek"); return 1; }
    fputc(0, f);
    fflush(f);
    /* reopen for pwrite? Use fileno */
    int fd = fileno(f);
    /* thread ranges */
    uint64_t base = 1; /* n starts at 1 */
    /* total N values for n=1..N */
    worker_t ws[2];
    pthread_t ths[2];
    /* compute split by count */
    uint64_t total = N;
    uint64_t half = total / threads;
    /* ranges in n */
    uint64_t cur = 1;
    for (int i = 0; i < threads; i++) {
        uint64_t cnt = (i == threads-1) ? (total - (half*(threads-1))) : half;
        uint64_t s = cur;
        uint64_t e = cur + cnt - 1;
        cur = e + 1;
        /* write to preallocated offset: (s-1)*8 */
        ws[i].n_start = s;
        ws[i].n_end = e;
        ws[i].out = NULL; /* use pwrite via fd+offset */
        /* store fd/offset in out? We'll make worker use fd and base offset */
    }
    /* Need redesign: pass fd and offset. Let's instead have workers write to temp files and concat. Simpler and safe. */
    fclose(f);
    /* Remove prealloc file; we'll build via temp segments */
    remove(outpath);
    /* temp segment files */
    char segpaths[2][256];
    for (int i = 0; i < threads; i++) {
        snprintf(segpaths[i], sizeof(segpaths[i]), "%s.seg%d", outpath, i);
    }
    cur = 1;
    for (int i = 0; i < threads; i++) {
        uint64_t cnt = (i == threads-1) ? (total - (half*(threads-1))) : half;
        uint64_t s = cur;
        uint64_t e = cur + cnt - 1;
        cur = e + 1;
        ws[i].n_start = s;
        ws[i].n_end = e;
        ws[i].out = fopen(segpaths[i], "wb");
        if (!ws[i].out) { perror("segfopen"); return 1; }
        ws[i].maxval = 0; ws[i].maxidx = 0; ws[i].count = 0;
    }
    for (int i = 0; i < threads; i++) {
        pthread_create(&ths[i], NULL, worker, &ws[i]);
    }
    for (int i = 0; i < threads; i++) pthread_join(ths[i], NULL);
    /* concatenate */
    f = fopen(outpath, "wb");
    if (!f) { perror("outfopen"); return 1; }
    for (int i = 0; i < threads; i++) {
        fclose(ws[i].out);
        FILE *sf = fopen(segpaths[i], "rb");
        if (!sf) { perror("segopen"); return 1; }
        char buf[1<<20];
        size_t r;
        while ((r = fread(buf,1,sizeof(buf),sf)) > 0) fwrite(buf,1,r,f);
        fclose(sf);
        remove(segpaths[i]);
    }
    fclose(f);
    /* aggregate */
    uint64_t gmax=0, gmaxi=0;
    for (int i=0;i<threads;i++) if (ws[i].maxval > gmax) { gmax=ws[i].maxval; gmaxi=ws[i].maxidx; }
    fprintf(stdout, "N=%llu max=%llu at n=%llu\n", (unsigned long long)N, (unsigned long long)gmax, (unsigned long long)gmaxi);
    /* checkpoints: max up to each million? We'll just final; could add. */
    return 0;
}
