#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <time.h>

static void logtime(const char* msg) {
    time_t t = time(NULL);
    struct tm* tm = gmtime(&t);
    fprintf(stderr, "[%04d-%02d-%02dT%02d:%02d:%02dZ] %s\n",
            tm->tm_year+1900, tm->tm_mon+1, tm->tm_mday,
            tm->tm_hour, tm->tm_min, tm->tm_sec, msg);
    fflush(stderr);
}

int main(int argc, char** argv) {
    if (argc < 2) { fprintf(stderr, "usage: %s N [outfile]\n", argv[0]); return 1; }
    unsigned long long N = strtoull(argv[1], NULL, 10);
    if (N < 1) { fprintf(stderr, "N>=1\n"); return 1; }

    logtime("allocating sigma array");
    uint32_t* sigma = calloc(N+1, sizeof(uint32_t));
    if (!sigma) { fprintf(stderr, "OOM sigma\n"); return 2; }

    logtime("sieving sigma");
    for (unsigned long long d = 1; d <= N; d++) {
        for (unsigned long long m = d; m <= N; m += d) {
            sigma[m] += (uint32_t)d;
        }
    }
    logtime("sigma sieve done");

    logtime("allocating indeg array");
    uint32_t* indeg = calloc(N+1, sizeof(uint32_t));
    if (!indeg) { fprintf(stderr, "OOM indeg\n"); return 2; }

    logtime("computing indegrees");
    for (unsigned long long x = 2; x <= N; x++) {
        unsigned long long s = sigma[x];
        if (s <= N) indeg[s]++;
    }
    logtime("indegrees done");

    free(sigma);
    sigma = NULL;
    logtime("freed sigma");

    /* milestones */
    unsigned long long milestones[] = {1000000ULL, 10000000ULL, 50000000ULL, 100000000ULL};
    int nm = 4;

    logtime("accumulating component count");
    unsigned long long c = 0;
    unsigned long long a = 0;
    FILE* out = stdout;
    if (argc >= 3) {
        out = fopen(argv[2], "w");
        if (!out) { perror("fopen"); return 3; }
    }
    for (unsigned long long n = 1; n <= N; n++) {
        c += indeg[n];
        a = n - c;
        for (int i = 0; i < nm; i++) {
            if (n == milestones[i] && n <= N) {
                fprintf(stderr, "MILESTONE n=%llu a(n)=%llu\n", n, a);
                fflush(stderr);
                fprintf(out, "n=%llu a=%llu\n", n, a);
                fflush(out);
            }
        }
    }
    fprintf(stderr, "FINAL N=%llu a(N)=%llu\n", N, a);
    fprintf(out, "N=%llu a=%llu\n", N, a);
    fflush(out);
    if (out != stdout) fclose(out);

    free(indeg);
    logtime("done");
    return 0;
}
