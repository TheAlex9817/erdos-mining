#include <bits/stdc++.h>
using namespace std;

int main(int argc, char** argv) {
    long long N = 1000000;
    if (argc > 1) N = atoll(argv[1]);
    long long KSTART = 2;
    if (argc > 3) KSTART = atoll(argv[3]);
    // linear sieve for smallest prime factor up to N+1
    vector<int> spf((size_t)N + 2);
    vector<int> primes;
    primes.reserve(700000);
    for (long long i = 2; i <= N + 1; ++i) {
        if (spf[i] == 0) { spf[i] = (int)i; primes.push_back((int)i); }
        for (int p : primes) {
            long long x = i * p;
            if (x > N + 1) break;
            if (p > spf[i]) break;
            if (spf[x] == 0) spf[x] = p;
        }
    }
    spf[1] = 1;

    auto digit_sum = [&](long long x, int p) {
        int s = 0;
        while (x > 0) { s += (int)(x % p); x /= p; }
        return s;
    };
    // v_p(C(2k,k)) = (2*s_p(k) - s_p(2k))/(p-1)
    auto vp_central = [&](long long k, int p) {
        int sk = digit_sum(k, p);
        int s2k = digit_sum(2LL * k, p);
        int num = 2 * sk - s2k;
        return num / (p - 1);
    };

    string path = (argc > 2) ? argv[2] : "all_k.txt";
    ofstream out(path);
    if (!out) { fprintf(stderr, "cannot open output %s\n", path.c_str()); return 1; }

    long long hits = 0;
    long long last = 0;
    for (long long k = KSTART; k <= N; ++k) {
        long long m = k + 1;
        long long x = m;
        bool ok = true;
        while (x > 1) {
            int p = spf[x];
            int a = 0;
            while (x % p == 0) { x /= p; ++a; }
            int vp = vp_central(k, p);
            if (vp < 2 * a) { ok = false; break; }
        }
        if (ok) { out << k << "\n"; ++hits; last = k; }
    }
    out.close();
    fprintf(stderr, "N=%lld KSTART=%lld hits=%lld last=%lld\n", N, KSTART, hits, last);
    return 0;
}
