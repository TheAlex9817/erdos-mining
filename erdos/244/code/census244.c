#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(int argc, char **argv) {
    if (argc != 4) {
        fprintf(stderr, "usage: %s BASE N OUTPUT_LIST\n", argv[0]);
        return 2;
    }
    int base = atoi(argv[1]);
    long long N = atoll(argv[2]);
    if (base < 2 || N < 2) {
        fprintf(stderr, "bad args\n");
        return 2;
    }

    /* sieve primes up to N */
    char *comp = calloc((size_t)N + 1, 1);
    if (!comp) { perror("calloc comp"); return 1; }
    /* primes */
    size_t prime_cap = N / 10 + 1000;
    long long *primes = malloc(prime_cap * sizeof(long long));
    if (!primes) { perror("malloc primes"); return 1; }
    size_t nprimes = 0;
    for (long long i = 2; i <= N; i++) {
        if (!comp[i]) {
            if (nprimes == prime_cap) {
                prime_cap *= 2;
                primes = realloc(primes, prime_cap * sizeof(long long));
                if (!primes) { perror("realloc primes"); return 1; }
            }
            primes[nprimes++] = i;
            if (i * i <= N) {
                for (long long j = i * i; j <= N; j += i) comp[j] = 1;
            }
        }
    }

    /* powers of base */
    long long powers[64];
    int npow = 0;
    long long q = 1;
    while (q <= N) {
        powers[npow++] = q;
        if (q > N / base) break;
        q *= base;
    }

    char *rep = calloc((size_t)N + 1, 1);
    if (!rep) { perror("calloc rep"); return 1; }

    /* mark representable p + base^k */
    for (size_t pi = 0; pi < nprimes; pi++) {
        long long p = primes[pi];
        for (int ki = 0; ki < npow; ki++) {
            long long v = p + powers[ki];
            if (v > N) break;
            rep[v] = 1;
        }
    }

    /* prefix thresholds */
    long long thresholds[16];
    int nth = 0;
    for (long long t = 1000; t <= N; t *= 10) thresholds[nth++] = t;
    if (thresholds[nth-1] != N) thresholds[nth++] = N;

    long long prefix_rep[16] = {0};
    long long prefix_all[16] = {0};

    FILE *out = fopen(argv[3], "w");
    if (!out) { perror("fopen output"); return 1; }
    char *buf = malloc(1 << 20);
    if (buf) setvbuf(out, buf, _IOFBF, 1 << 20);

    long long count_all = 0, count_odd = 0;
    long long rcount = 0;
    int ti = 0;
    for (long long n = 1; n <= N; n++) {
        if (rep[n]) rcount++;
        else {
            count_all++;
            if (n & 1) count_odd++;
            char tmp[16];
            int len = 0;
            long long x = n;
            char rev[16];
            int rl = 0;
            do { rev[rl++] = '0' + (x % 10); x /= 10; } while (x);
            while (rl) tmp[len++] = rev[--rl];
            tmp[len++] = '\n';
            if (fwrite(tmp, 1, len, out) != (size_t)len) { perror("fwrite"); return 1; }
        }
        if (ti < nth && n == thresholds[ti]) {
            prefix_rep[ti] = rcount;
            prefix_all[ti] = n - rcount;
            ti++;
        }
    }
    fclose(out);

    fprintf(stderr, "base=%d N=%lld primes=%zu powers=%d nonrep_all=%lld nonrep_odd=%lld\n",
            base, N, nprimes, npow, count_all, count_odd);
    for (int i = 0; i < nth; i++) {
        fprintf(stderr, "X=%lld representable=%lld nonrepresentable=%lld density_rep=%.9f\n",
                thresholds[i], prefix_rep[i], prefix_all[i],
                (double)prefix_rep[i] / (double)thresholds[i]);
    }
    return 0;
}
