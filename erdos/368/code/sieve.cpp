#include <bits/stdc++.h>
using namespace std;

int main(int argc, char** argv) {
    if (argc < 3) { fprintf(stderr, "usage: sieve N out.bin [bfile]\n"); return 1; }
    long long N = atoll(argv[1]);
    const char* out = argv[2];
    const char* bfile = (argc>=4)? argv[3] : nullptr;
    long long M = N + 1;
    vector<uint32_t> gpf(M+1, 0);
    for (long long p = 2; p <= M; ++p) {
        if (gpf[p] != 0) continue;
        for (long long j = p; j <= M; j += p) gpf[j] = (uint32_t)p;
    }
    gpf[1] = 1;

    // verify against b-file if provided
    if (bfile) {
        FILE* bf = fopen(bfile, "r");
        if (bf) {
            long long n; int val; int mism=0; long long checked=0;
            while (fscanf(bf, "%lld %d", &n, &val) == 2) {
                if (n > N) break;
                uint32_t a=gpf[n], b=gpf[n+1];
                uint32_t F = a>b?a:b;
                checked++;
                if ((int)F != val) { mism++; if (mism<=10) fprintf(stderr,"MISMATCH n=%lld got=%u exp=%d\n", n, F, val); }
            }
            fclose(bf);
            fprintf(stderr, "checked=%lld mismatches=%d\n", checked, mism);
            if (mism) return 2;
        }
    }

    // suffix minima
    vector<pair<long long,uint32_t>> suff;
    uint32_t curmin = UINT_MAX;
    for (long long n = N; n >= 1; --n) {
        uint32_t a=gpf[n], b=gpf[n+1];
        uint32_t F = a>b?a:b;
        if (F < curmin) { curmin = F; suff.push_back({n, F}); }
    }
    reverse(suff.begin(), suff.end());

    // lastpos for each F value
    vector<long long> lastpos(M+2, -1);
    for (long long n = 1; n <= N; ++n) {
        uint32_t a=gpf[n], b=gpf[n+1];
        uint32_t F = a>b?a:b;
        lastpos[F] = n;
    }
    // primes up to M
    vector<char> isp(M+1,1); isp[0]=isp[1]=0;
    for (long long i=2;i<=M;++i) if(isp[i]) for(long long j=i*i;j<=M;j+=i) isp[j]=0;

    // write full F
    FILE* f = fopen(out, "wb");
    if (!f) { perror("fopen"); return 1; }
    fwrite(&N, sizeof(N), 1, f);
    for (long long n = 1; n <= N; ++n) {
        uint32_t a=gpf[n], b=gpf[n+1];
        uint32_t F = a>b?a:b;
        fwrite(&F, sizeof(F), 1, f);
    }
    fclose(f);

    char side[4096];
    snprintf(side, sizeof(side), "%s.suffix.tsv", out);
    FILE* s = fopen(side, "w");
    fprintf(s, "n\tF(n)\n");
    for (auto& pr : suff) fprintf(s, "%lld\t%u\n", pr.first, pr.second);
    fclose(s);

    // thresholds: for each prime p, largest n with F<=p
    snprintf(side, sizeof(side), "%s.thresholds.tsv", out);
    s = fopen(side, "w");
    fprintf(s, "p\tmax_n_with_F_le_p\n");
    long long running = -1;
    // iterate primes ascending; running = max lastpos[v] for v<=p
    // We'll iterate value v from 2..M tracking, but only output at primes.
    long long vi = 2;
    // simpler: for each prime p ascending, scan v from prev+1..p
    long long prev = 1;
    for (long long p = 2; p <= M; ++p) {
        if (!isp[p]) continue;
        if (p > 100000) break; // limit output
        for (long long v = prev+1; v <= p; ++v) {
            if (lastpos[v] > running) running = lastpos[v];
        }
        prev = p;
        fprintf(s, "%lld\t%lld\n", p, running);
    }
    fclose(s);

    fprintf(stderr, "N=%lld suffix_records=%zu\n", N, suff.size());
    return 0;
}
