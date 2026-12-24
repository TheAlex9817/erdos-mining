#include <bits/stdc++.h>
using namespace std;

static inline void clear_bit(vector<uint64_t>& bs, size_t i){ bs[i>>6] &= ~(1ULL<<(i&63)); }
static inline bool get_bit(const vector<uint64_t>& bs, size_t i){ return (bs[i>>6]>>(i&63)) & 1ULL; }

int main(int argc, char** argv){
    if(argc < 2){ fprintf(stderr,"usage: %s X [outpath]\n", argv[0]); return 1; }
    long long X = atoll(argv[1]);
    long long M = 1000; // margin beyond X to find next squarefree
    long long LIMIT = X + M;
    if(LIMIT < X){ fprintf(stderr,"overflow\n"); return 1; }

    // simple sieve primes up to sqrt(LIMIT)
    long long sq = (long long)sqrtl((long double)LIMIT) + 2;
    vector<char> iscomp(sq+1,0);
    vector<long long> primes;
    for(long long i=2;i<=sq;i++){
        if(!iscomp[i]){ primes.push_back(i);
            for(long long j=i*i;j<=sq;j+=i) iscomp[j]=1;
        }
    }

    // bitset all 1
    size_t nbits = (size_t)LIMIT + 2;
    vector<uint64_t> bs((nbits+63)/64, ~0ULL);

    for(long long p : primes){
        long long pp = p*p;
        // mark multiples of pp
        long long start = pp;
        // first multiple >= pp
        for(long long m = start; m <= LIMIT; m += pp){
            clear_bit(bs, (size_t)m);
        }
    }
    // 0 not squarefree
    clear_bit(bs, 0);

    long long Q = 0; // # squarefree <= X
    unsigned long long sumsq = 0;
    unsigned long long ngaps = 0;
    int maxgap = 0;
    vector<unsigned long long> gapcount;
    long long prev = -1;
    bool done = false;
    for(long long i=1; i<=LIMIT && !done; i++){
        if(!get_bit(bs,(size_t)i)) continue;
        if(i <= X) Q++;
        if(prev != -1){
            if(prev < X){
                long long gap = i - prev;
                sumsq += (unsigned long long)gap*gap;
                ngaps++;
                if(gap > maxgap) maxgap = (int)gap;
                if((size_t)gap >= gapcount.size()) gapcount.resize(gap+1,0);
                gapcount[gap]++;
            }
            if(prev < X && i > X){
                done = true;
            }
        }
        prev = i;
    }

    // output
    printf("X=%lld\n", X);
    printf("Q=%lld\n", Q); // # squarefree <= X
    printf("ngaps=%llu\n", ngaps);
    printf("sumsq=%llu\n", sumsq);
    printf("maxgap=%d\n", maxgap);
    // L as long double
    long double L = (long double)sumsq / (long double)X;
    printf("L=%.15Lf\n", L);
    printf("mean_sq_gap=%.15Lf\n", (long double)sumsq/(long double)ngaps);
    printf("density=%.15Lf\n", (long double)Q/(long double)X);
    printf("gapdist:");
    for(size_t g=1; g<gapcount.size(); g++){
        if(gapcount[g]) printf(" %zu:%llu", g, gapcount[g]);
    }
    printf("\n");
    if(argc >= 3){
        FILE* f = fopen(argv[2],"w");
        if(f){
            fprintf(f,"X=%lld\nQ=%lld\nngaps=%llu\nsumsq=%llu\nmaxgap=%d\nL=%.17Lf\nmean_sq_gap=%.17Lf\ndensity=%.17Lf\n",
                X,Q,ngaps,sumsq,maxgap,L,(long double)sumsq/(long double)ngaps,(long double)Q/(long double)X);
            fprintf(f,"gapdist:");
            for(size_t g=1; g<gapcount.size(); g++) if(gapcount[g]) fprintf(f," %zu:%llu", g, gapcount[g]);
            fprintf(f,"\n");
            fclose(f);
        }
    }
    return 0;
}
