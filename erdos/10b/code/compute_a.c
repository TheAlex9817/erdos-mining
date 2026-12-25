#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <omp.h>

static int N;
static unsigned char *is_prime;
static unsigned char *a;
static int maxE;
static int pow2[64];

static int *primes;
static int nprimes;

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr,"usage: %s N outpath\n", argv[0]); return 1; }
    N = atoi(argv[1]);

    is_prime = calloc((size_t)N + 1, 1);
    for (int i = 2; i <= N; i++) is_prime[i] = 1;
    is_prime[0] = is_prime[1] = 0;
    for (int i = 2; (long long)i * i <= N; i++) {
        if (is_prime[i]) {
            for (int j = i * i; j <= N; j += i) is_prime[j] = 0;
        }
    }

    /* prime list */
    nprimes = 0;
    for (int i = 2; i <= N; i++) if (is_prime[i]) nprimes++;
    primes = malloc((size_t)nprimes * sizeof(int));
    int idx = 0;
    for (int i = 2; i <= N; i++) if (is_prime[i]) primes[idx++] = i;

    a = calloc((size_t)N + 1, 1);
    for (int i = 0; i <= N; i++) a[i] = 255;
    for (int i = 2; i <= N; i++) if (is_prime[i]) a[i] = 0;

    maxE = 0;
    while ((1LL << (maxE + 1)) <= N) maxE++;
    for (int e = 0; e <= maxE; e++) pow2[e] = 1 << e;

    /* k = 1 */
    #pragma omp parallel for schedule(static)
    for (int pi = 0; pi < nprimes; pi++) {
        int p = primes[pi];
        for (int e = 0; e <= maxE; e++) {
            int n = p + pow2[e];
            if (n > N) continue;
            if (a[n] == 255) a[n] = 1;
        }
    }

    /* k = 2 */
    #pragma omp parallel for schedule(static)
    for (int pi = 0; pi < nprimes; pi++) {
        int p = primes[pi];
        for (int e = 0; e <= maxE; e++) {
            for (int f = e + 1; f <= maxE; f++) {
                int n = p + pow2[e] + pow2[f];
                if (n > N) continue;
                if (a[n] == 255) a[n] = 2;
            }
        }
    }

    /* k = 3 */
    #pragma omp parallel for schedule(static)
    for (int pi = 0; pi < nprimes; pi++) {
        int p = primes[pi];
        for (int e = 0; e <= maxE; e++) {
            for (int f = e + 1; f <= maxE; f++) {
                for (int g = f + 1; g <= maxE; g++) {
                    int n = p + pow2[e] + pow2[f] + pow2[g];
                    if (n > N) continue;
                    if (a[n] == 255) a[n] = 3;
                }
            }
        }
    }

    /* write packed 2-bit values for n=0..N (n=0,1 unused but packed as 0) */
    FILE *f = fopen(argv[2], "wb");
    if (!f) { perror("fopen"); return 1; }
    size_t nbytes = ((size_t)N + 1 + 3) / 4; /* two bits per value */
    unsigned char *packed = calloc(nbytes, 1);
    for (int n = 0; n <= N; n++) {
        unsigned char v = a[n];
        if (v >= 4) v = 3; /* should not happen */
        int byte = n / 4;
        int shift = (n % 4) * 2;
        packed[byte] |= (v & 3) << shift;
    }
    fwrite(packed, 1, nbytes, f);
    fclose(f);

    /* summary */
    long long counts[8] = {0};
    int maxk = 0, maxn = 0; int first3 = -1;
    for (int n = 2; n <= N; n++) {
        if (a[n] < 8) counts[a[n]]++;
        if (a[n] < 250 && a[n] > maxk) { maxk = a[n]; maxn = n; }
        if (a[n] == 3 && first3 < 0) first3 = n;
    }
    fprintf(stderr, "N=%d maxk=%d at n=%d first3=%d\n", N, maxk, maxn, first3);
    for (int k = 0; k <= 7; k++) fprintf(stderr, "count k=%d: %lld\n", k, counts[k]);
    long long unres = 0;
    for (int n = 2; n <= N; n++) if (a[n] >= 250) unres++;
    fprintf(stderr, "unresolved=%lld\n", unres);
    return 0;
}
