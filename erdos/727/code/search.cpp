#include <bits/stdc++.h>
using namespace std;

int main(int argc, char** argv) {
    int N = 1000000;
    if (argc > 1) N = atoi(argv[1]);
    // linear sieve for spf
    vector<int> spf(N+2);
    vector<int> primes;
    primes.reserve(80000);
    for (int i = 2; i <= N+1; ++i) {
        if (spf[i] == 0) { spf[i] = i; primes.push_back(i); }
        for (int p : primes) {
            long long x = 1LL*i*p;
            if (x > N+1) break;
            if (p > spf[i]) break;
            if (spf[x] == 0) spf[x] = p;
        }
    }
    // ensure spf for 1
    spf[1] = 1;
    auto vp_factor = [&](int n, int p) {
        int e = 0;
        while (n % p == 0) { n /= p; ++e; }
        return e;
    };
    auto digit_sum = [&](long long x, int p) {
        int s = 0;
        while (x > 0) { s += x % p; x /= p; }
        return s;
    };
    // v_p(C(2k,k)) = (2*s_p(k) - s_p(2k))/(p-1)
    auto vp_central = [&](int k, int p) {
        int sk = digit_sum(k, p);
        int s2k = digit_sum(2LL*k, p);
        int num = 2*sk - s2k;
        return num / (p - 1);
    };
    vector<int> hits;
    hits.reserve(100000);
    for (int k = 2; k <= N; ++k) {
        int m = k + 1;
        // factor m
        // collect distinct primes
        int x = m;
        bool ok = true;
        while (x > 1) {
            int p = spf[x];
            int a = 0;
            while (x % p == 0) { x /= p; ++a; }
            int vp = vp_central(k, p);
            if (vp < 2*a) { ok = false; break; }
        }
        if (ok) hits.push_back(k);
    }
    // write to argv[2] (required or default stdout file)
    string path = (argc > 2) ? argv[2] : "all_k.txt";
    ofstream out2(path);
    for (int k : hits) out2 << k << "\n";
    out2.close();
    fprintf(stderr, "N=%d hits=%zu last=%d\n", N, hits.size(), hits.empty()?0:hits.back());
    return 0;
}