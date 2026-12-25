#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <pthread.h>

typedef struct { uint64_t n_start, n_end; FILE *out; uint64_t maxval; uint64_t maxidx; } worker_t;

static inline uint64_t a_of(uint64_t n) {
    __uint128_t m = (__uint128_t)n * (n + 1);
    uint64_t t = (uint64_t)m; /* m fits in 64 bits for n<=1e8 (~1e16) */
    /* m may exceed 2^64? n=1e8 => 1e16, no */
    uint64_t v2 = 0, v3 = 0;
    uint64_t x = t;
    while ((x & 1ULL) == 0ULL) { x >>= 1; v2++; }
    while (x % 3ULL == 0ULL) { x /= 3ULL; v3++; }
    uint64_t val = 1ULL;
    for (uint64_t i = 0; i < v2; i++) val <<= 1;
    for (uint64_t i = 0; i < v3; i++) val *= 3ULL;
    return val;
}

static void *worker(void *arg) {
    worker_t *w = (worker_t*)arg;
    uint64_t maxv = 0, maxi = 0;
    for (uint64_t n = w->n_start; n <= w->n_end; n++) {
        uint64_t v = a_of(n);
        if (fwrite(&v, sizeof(v), 1, w->out) != 1) { perror("fwrite"); exit(1); }
        if (v > maxv) { maxv = v; maxi = n; }
    }
    w->maxval = maxv; w->maxidx = maxi;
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

    char segpaths[2][512];
    worker_t ws[2];
    pthread_t ths[2];
    uint64_t total = N;
    uint64_t half = total / threads;
    uint64_t cur = 1;
    for (int i = 0; i < threads; i++) {
        uint64_t cnt = (i == threads-1) ? (total - (half*(threads-1))) : half;
        uint64_t s = cur;
        uint64_t e = cur + cnt - 1;
        cur = e + 1;
        snprintf(segpaths[i], sizeof(segpaths[i]), "%s.seg%d", outpath, i);
        ws[i].n_start = s;
        ws[i].n_end = e;
        ws[i].out = fopen(segpaths[i], "wb");
        if (!ws[i].out) { perror("segfopen"); return 1; }
        ws[i].maxval = 0; ws[i].maxidx = 0;
    }
    for (int i = 0; i < threads; i++) pthread_create(&ths[i], NULL, worker, &ws[i]);
    for (int i = 0; i < threads; i++) pthread_join(ths[i], NULL);
    FILE *f = fopen(outpath, "wb");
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
    uint64_t gmax=0, gmaxi=0;
    for (int i=0;i<threads;i++) if (ws[i].maxval > gmax) { gmax=ws[i].maxval; gmaxi=ws[i].maxidx; }
    fprintf(stdout, "N=%llu max=%llu at n=%llu\n", (unsigned long long)N, (unsigned long long)gmax, (unsigned long long)gmaxi);
    return 0;
}
