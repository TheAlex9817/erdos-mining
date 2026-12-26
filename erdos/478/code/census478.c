/* Erdos #478 / OEIS A210184: |{k! mod p : 1 <= k <= p-1}| for primes p.
 * Computes the number of distinct nonzero residues of k! mod p for k=1..p-1.
 * OEIS A210184 counts one more (includes the residue 0 from p!); our value = A210184(p)-1.
 * Single-threaded, memory O(N). */
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "usage: %s N [outfile]\n", argv[0]); return 2; }
    long long N = atoll(argv[1]);
    FILE *out = stdout;
    if (argc >= 3) { out = fopen(argv[2], "w"); if (!out) { perror("fopen"); return 1; } }

    /* sieve of Eratosthenes up to N */
    char *iscomp = calloc((size_t)N + 1, 1);
    if (!iscomp) { fprintf(stderr, "oom sieve\n"); return 1; }
    for (long long i = 2; i * i <= N; i++) {
        if (!iscomp[i]) {
            for (long long j = i * i; j <= N; j += i) iscomp[j] = 1;
        }
    }

    /* visited markers sized N+1; touched list for O(number of distinct) reset */
    char *seen = calloc((size_t)N + 1, 1);
    int *touched = malloc(((size_t)N + 1) * sizeof(int));
    if (!seen || !touched) { fprintf(stderr, "oom seen\n"); return 1; }

    fprintf(out, "# p |A_p|  (|{k! mod p : 1<=k<=p-1}|); primes p <= %lld\n", N);
    long long nprimes = 0;
    for (long long p = 2; p <= N; p++) {
        if (iscomp[p]) continue;
        long long f = 1;
        long long cnt = 0;
        int nt = 0;
        for (long long k = 1; k <= p - 1; k++) {
            f = (f * k) % p;
            int r = (int)f;
            if (!seen[r]) { seen[r] = 1; cnt++; touched[nt++] = r; }
        }
        for (int i = 0; i < nt; i++) seen[touched[i]] = 0;
        fprintf(out, "%lld %lld\n", p, cnt);
        nprimes++;
    }
    fprintf(stderr, "primes=%lld N=%lld\n", nprimes, N);
    if (out != stdout) fclose(out);
    return 0;
}
