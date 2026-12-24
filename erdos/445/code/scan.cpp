#include <bits/stdc++.h>
using namespace std;

static long long extgcd(long long a, long long b, long long &x, long long &y) {
    if (b == 0) { x = 1; y = 0; return a; }
    long long x1, y1;
    long long g = extgcd(b, a % b, x1, y1);
    x = y1;
    y = x1 - (a / b) * y1;
    return g;
}

static long long invmod(long long a, long long p) {
    long long x, y;
    extgcd(a, p, x, y);
    x %= p;
    if (x < 0) x += p;
    return x;
}

int main(int argc, char** argv) {
    long long P = 100000;
    if (argc > 1) P = atoll(argv[1]);
    vector<char> iscomp(P + 1, 0);
    vector<long long> primes;
    for (long long i = 2; i <= P; ++i) {
        if (!iscomp[i]) {
            primes.push_back(i);
            for (long long j = i * i; j <= P; j += i) iscomp[j] = 1;
        }
    }
    printf("p,L,maxempty,start_residue,c_p,ratio_p0.75\n");
    long long globalMaxL = 0;
    long long globalMaxP = 0;
    long long globalStart = 0;
    for (long long p : primes) {
        if (p < 3) continue;
        vector<long long> inv(p);
        for (long long r = 1; r < p; ++r) inv[r] = invmod(r, p);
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
        printf("%lld,%lld,%lld,%lld,%.10f,%.10f\n", p, L, maxEmpty, bestStart, cp, ratio);
        if (L > globalMaxL) {
            globalMaxL = L;
            globalMaxP = p;
            globalStart = bestStart;
        }
    }
    fprintf(stderr, "GLOBAL_MAX p=%lld L=%lld start=%lld\n", globalMaxP, globalMaxL, globalStart);
    return 0;
}
