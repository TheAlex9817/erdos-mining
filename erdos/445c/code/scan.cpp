#include <bits/stdc++.h>
#include <omp.h>
using namespace std;

// Linear-time modular inverse: inv[r] = r^{-1} mod p, for r=1..p-1.
static void linear_inv(long long p, vector<long long>& inv) {
    inv.assign(p, 0);
    if (p <= 1) return;
    inv[1] = 1;
    for (long long i = 2; i < p; ++i) {
        long long q = p / i;
        long long rem = p % i;
        // inv[i] = (p - q * inv[rem]) % p
        long long v = (q * inv[rem]) % p;
        inv[i] = (p - v) % p;
        if (inv[i] == 0 && i != 1) inv[i] = 0; // 0 only if impossible
    }
}

struct Row {
    long long p;
    long long L;
    long long maxempty;
    long long start;
    double cp;
    double ratio;
};

int main(int argc, char** argv) {
    long long P = 100000;
    if (argc > 1) P = atoll(argv[1]);
    int threads = 1;
    if (argc > 2) threads = atoi(argv[2]);
    if (threads < 1) threads = 1;
    if (threads > 2) threads = 2;
    omp_set_num_threads(threads);

    vector<char> iscomp(P + 1, 0);
    vector<long long> primes;
    for (long long i = 2; i <= P; ++i) {
        if (!iscomp[i]) {
            primes.push_back(i);
            for (long long j = i * i; j <= P; j += i) iscomp[j] = 1;
        }
    }

    printf("p,L,maxempty,start_residue,c_p,ratio_p0.75\n");
    fflush(stdout);

    size_t npr = primes.size();
    vector<Row> rows(npr);
    long long globalMaxL = 0;
    long long globalMaxP = 0;
    long long globalStart = 0;
    double globalMaxRatio = 0;
    long long globalMaxRatioP = 0;

    #pragma omp parallel
    {
        long long lMaxL = 0, lMaxP = 0, lStart = 0;
        double lMaxRatio = 0; long long lMaxRatioP = 0;
        #pragma omp for schedule(dynamic, 4)
        for (size_t idx = 0; idx < npr; ++idx) {
            long long p = primes[idx];
            if (p < 3) {
                rows[idx].p = p; rows[idx].L = 0; rows[idx].maxempty = 0;
                rows[idx].start = 0; rows[idx].cp = 0; rows[idx].ratio = 0;
                continue;
            }
            vector<long long> inv;
            linear_inv(p, inv);
            long long K = -1;
            long long maxEmpty = 0;
            long long bestStart = 0;
            for (long long i = 0; i < 2 * p; ++i) {
                long long x = i % p;
                if (x != 0) {
                    long long y0 = inv[x];
                    long long diff = i - y0;
                    long long tfloor = diff >= 0 ? diff / p : - ((-diff + p - 1) / p);
                    if (tfloor >= 0) {
                        long long y = y0 + tfloor * p;
                        if (y <= i && i - y < p) {
                            if (y > K) K = y;
                        }
                    }
                }
                long long empty;
                if (K < 0) empty = i + 1;
                else empty = i - K;
                if (empty > p - 1) empty = p - 1;
                if (empty > maxEmpty) {
                    maxEmpty = empty;
                    bestStart = (i - empty + 1) % p;
                    if (bestStart < 0) bestStart += p;
                }
            }
            long long L = maxEmpty + 1;
            double cp = log((double)L) / log((double)p);
            double ratio = (double)L / pow((double)p, 0.75);
            rows[idx].p = p;
            rows[idx].L = L;
            rows[idx].maxempty = maxEmpty;
            rows[idx].start = bestStart;
            rows[idx].cp = cp;
            rows[idx].ratio = ratio;
            if (L > lMaxL) { lMaxL = L; lMaxP = p; lStart = bestStart; }
            if (ratio > lMaxRatio) { lMaxRatio = ratio; lMaxRatioP = p; }
        }
        #pragma omp critical
        {
            if (lMaxL > globalMaxL) { globalMaxL = lMaxL; globalMaxP = lMaxP; globalStart = lStart; }
            if (lMaxRatio > globalMaxRatio) { globalMaxRatio = lMaxRatio; globalMaxRatioP = lMaxRatioP; }
        }
    }

    for (size_t idx = 0; idx < npr; ++idx) {
        if (rows[idx].p < 3) continue;
        printf("%lld,%lld,%lld,%lld,%.10f,%.10f\n",
               rows[idx].p, rows[idx].L, rows[idx].maxempty, rows[idx].start,
               rows[idx].cp, rows[idx].ratio);
    }
    fflush(stdout);
    fprintf(stderr, "GLOBAL_MAX p=%lld L=%lld start=%lld\n", globalMaxP, globalMaxL, globalStart);
    fprintf(stderr, "GLOBAL_MAX_RATIO p=%lld ratio=%.10f\n", globalMaxRatioP, globalMaxRatio);
    return 0;
}
