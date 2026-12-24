#include <bits/stdc++.h>
using namespace std;
typedef unsigned long long u64;
typedef long long i64;

int main(int argc, char** argv){
    u64 X = 1000000000000ULL;
    if(argc>1) X = strtoull(argv[1],nullptr,10);
    // K = floor(cuberoot X)
    u64 K = 1;
    while((K+1)*(K+1)*(K+1) <= X) K++;
    // enumerate unordered pairs a>=b>=1 with sum<=X
    vector<u64> sums;
    sums.reserve((size_t)K*(K+1)/2);
    for(u64 a=1; a<=K; a++){
        u64 a3=a*a*a;
        if(a3>X) break;
        for(u64 b=1; b<=a; b++){
            u64 b3=b*b*b;
            u64 s=a3+b3;
            if(s>X) break;
            sums.push_back(s);
        }
    }
    sort(sums.begin(), sums.end());
    // scan runs
    u64 maxfreq=0;
    vector<u64> maxns;
    // histogram freq->count of n
    map<u64,u64> hist;
    u64 distinct=0, totalpairs=sums.size();
    // checkpoints
    vector<u64> cps = {1000ULL,10000ULL,100000ULL,1000000ULL,10000000ULL,100000000ULL,1000000000ULL,10000000000ULL,100000000000ULL,1000000000000ULL};
    // maxfreq per checkpoint
    map<u64,u64> cpmax;
    for(u64 c: cps) if(c<=X) cpmax[c]=0;
    size_t i=0;
    // We'll process runs; for each run determine n and freq.
    // To compute checkpoint max, we update as n increases.
    u64 curCpIdx=0;
    // find next checkpoint
    while(i<sums.size()){
        u64 n=sums[i];
        size_t j=i;
        while(j<sums.size() && sums[j]==n) j++;
        u64 f=j-i;
        distinct++;
        hist[f]++;
        if(f>maxfreq){ maxfreq=f; maxns.clear(); maxns.push_back(n); }
        else if(f==maxfreq) maxns.push_back(n);
        // checkpoints: for each checkpoint >= n not yet finalized? We'll just after full scan compute by filtering? Simpler: record maxfreq seen for n<=cp.
        i=j;
    }
    // checkpoint maxima: recompute by scanning distinct n again? We'll compute from sums: for each cp, max freq among n<=cp.
    // Do a second lightweight scan.
    for(auto &kv: cpmax){
        u64 cp=kv.first;
        // scan sums up to cp
        // find max run freq with n<=cp
        u64 mf=0;
        size_t a=0;
        while(a<sums.size() && sums[a]<=cp){
            u64 n=sums[a];
            size_t b=a;
            while(b<sums.size() && sums[b]==n) b++;
            u64 f=b-a;
            if(f>mf) mf=f;
            a=b;
        }
        kv.second=mf;
    }
    // output
    printf("X=%llu\n", (unsigned long long)X);
    printf("K=%llu\n", (unsigned long long)K);
    printf("total_pairs=%llu\n", (unsigned long long)totalpairs);
    printf("distinct_n=%llu\n", (unsigned long long)distinct);
    printf("max_partition_count=%llu\n", (unsigned long long)maxfreq);
    printf("num_n_attaining_max=%zu\n", maxns.size());
    printf("max_n_list (first 50):");
    for(size_t t=0;t<maxns.size() && t<50;t++) printf(" %llu", (unsigned long long)maxns[t]);
    printf("\n");
    printf("histogram (partition_count: num_n):\n");
    for(auto &kv: hist) printf("  %llu: %llu\n", (unsigned long long)kv.first, (unsigned long long)kv.second);
    printf("checkpoints (X: max_partition_count):\n");
    for(auto &kv: cpmax) printf("  %llu: %llu\n", (unsigned long long)kv.first, (unsigned long long)kv.second);
    // write maxns to file path given by argv2? We'll print to stderr file? Instead write to stdout marker.
    fprintf(stderr, "MAXNS:");
    for(u64 n: maxns) fprintf(stderr, " %llu", (unsigned long long)n);
    fprintf(stderr, "\n");
    return 0;
}