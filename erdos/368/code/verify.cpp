#include <bits/stdc++.h>
using namespace std;

// independent largest-prime-factor via trial division for a single n
uint32_t gpf_trial(long long x) {
    uint32_t best = 1;
    long long d = 2;
    // factor 2
    while (x % 2 == 0) { best = max(best, 2u); x/=2; }
    for (long long d = 3; d*d <= x; d += 2) {
        while (x % d == 0) { best = max(best, (uint32_t)d); x/=d; }
    }
    if (x > 1) best = max(best, (uint32_t)x);
    return best;
}

int main(int argc, char** argv) {
    if (argc < 2) { fprintf(stderr,"usage: verify file.bin [Nmax_sample]\n"); return 1; }
    FILE* f = fopen(argv[1], "rb");
    long long N; fread(&N, sizeof(N), 1, f);
    vector<uint32_t> F(N+1);
    for (long long i=1;i<=N;++i) fread(&F[i], sizeof(uint32_t), 1, f);
    fclose(f);

    // Independent full recompute via linear sieve for gpf up to N+1
    vector<uint32_t> gpf(N+2, 0);
    vector<int> primes;
    primes.reserve(N/10);
    for (int i=2; i<=N+1; ++i) {
        if (gpf[i]==0) { gpf[i]=i; primes.push_back(i); }
        for (int p : primes) {
            long long ip = 1LL*i*p;
            if (ip > N+1) break;
            gpf[ip] = p;
            if (i % p == 0) break;
        }
    }
    gpf[1]=1;
    // linear sieve above sets smallest prime factor, not largest. Need largest: recompute by marking.
    // Instead use independent simple sieve: for each prime p ascending set gpf2[j]=p
    vector<uint32_t> gpf2(N+2,0);
    // sieve primes
    vector<char> isp(N+2,1); isp[0]=isp[1]=0;
    for (long long i=2;i<=N+1;++i) if(isp[i]) for(long long j=i*i;j<=N+1;j+=i) isp[j]=0;
    for (long long p=2;p<=N+1;++p) if(isp[p]) for(long long j=p;j<=N+1;j+=p) gpf2[j]=p;
    gpf2[1]=1;

    long long mism=0;
    for (long long n=1;n<=N;++n) {
        uint32_t a=gpf2[n], b=gpf2[n+1];
        uint32_t Fc = a>b?a:b;
        if (Fc != F[n]) { mism++; if (mism<=10) fprintf(stderr,"MISMATCH n=%lld file=%u recomputed=%u\n", n, F[n], Fc); }
    }
    fprintf(stderr, "full_recompute mismatches=%lld / %lld\n", mism, N);

    // trial division check on suffix witnesses (read sidecar? hardcoded from file)
    // verify a few random small n by trial division
    mt19937_64 rng(12345);
    int sample=200;
    int bad=0;
    for (int t=0;t<sample;++t) {
        long long n = 1 + (rng() % min<long long>(N, 1000000));
        uint32_t a=gpf_trial(n), b=gpf_trial(n+1);
        uint32_t Ftd = a>b?a:b;
        if (Ftd != F[n]) { bad++; if (bad<=10) fprintf(stderr,"TD mismatch n=%lld file=%u td=%u\n", n, F[n], Ftd); }
    }
    fprintf(stderr, "trial_division_sample mismatches=%d / %d\n", bad, sample);
    return (mism==0 && bad==0)?0:1;
}
