#include <bits/stdc++.h>
using namespace std;
typedef unsigned long long u64;
typedef unsigned int u32;

int main(int argc,char**argv){
    if(argc<2){fprintf(stderr,"usage: %s N [segment]\n",argv[0]);return 1;}
    u64 X=atoll(argv[1]);
    u64 N=X+1; // sieve up to N to decide n<=X
    u64 seg = (argc>=3)?atoll(argv[2]):(1ULL<<22); // ~4M
    if(seg<1024) seg=1024;
    // primes up to sqrt(N)
    u64 limit=sqrtl((long double)N)+2;
    vector<char> iscomp(limit+1,0);
    vector<u64> primes;
    for(u64 i=2;i<=limit;i++){
        if(!iscomp[i]){
            primes.push_back(i);
            for(u64 j=i*i;j<=limit;j+=i) iscomp[j]=1;
        }
    }
    // segments
    u64 count=0; // n with P(n)<P(n+1), for n>=1? We'll handle n from 1
    // P(1): largest prime factor of 1? OEIS? A006530(1)=1. Need check. Sequence A070089 includes n=1? b-file first term 1. P(1)=1 < P(2)=2 yes. So define P(1)=1.
    // We'll compute LPF for n>=2; P(1)=1 manually.
    // previous LPF
    u64 prev_lpf=1; // for n=1
    // We need compare for n starting 1: P(1)<P(2). We'll set prev before processing n=2?
    // Strategy: process numbers in increasing order, maintain prev_lpf = P(current-1?) Let's just compute LPF array per segment and compare adjacent including boundary.
    // We'll keep 'last' = LPF of last number of previous segment.
    u64 last=1; // LPF(1)
    // checkpoints
    vector<u64> cps; // powers of 10
    for(u64 p=10;p<=N;p*=10) cps.push_back(p);
    size_t ci=0;
    // If N>=1, handle n=1 comparison needs P(2). We'll just process segments starting at 2.
    u64 low=2;
    // running total count up to current n? We count when moving from n to n+1? Let's count n such that P(n)<P(n+1). When we have P(k) and P(k-1), we can decide for n=k-1. We'll decide after computing P(k): if prev_lpf < cur_lpf count++. prev_lpf=cur for next.
    // Initially prev_lpf=P(1)=1. Need ensure first computed is P(2), compare P(1)<P(2).
    u64 processed=1; // last number whose LPF is in prev_lpf
    // We'll print checkpoints at powers: count of n <= X with property. Since property for n requires n+1, to know up to X need P up to X+1. We'll handle by counting when n becomes known.
    // We'll maintain count and when processed reaches a power+1? Simpler: after computing all P up to M, count complete for n up to M-1. We'll report at end and also periodic to stderr.
    while(low<=N){
        u64 high=min(low+seg-1,N);
        // array
        vector<u64> val(high-low+1);
        vector<u64> lpf(high-low+1,1);
        for(u64 i=0;i<val.size();i++) val[i]=low+i;
        for(u64 p: primes){
            if(p*p>high && p>limit) break;
            // first multiple >= low
            u64 start = ((low + p - 1)/p)*p;
            for(u64 m=start;m<=high;m+=p){
                u64 idx=m-low;
                while(val[idx]%p==0){ val[idx]/=p; if(lpf[idx]<p) lpf[idx]=p; }
            }
        }
        for(u64 i=0;i<val.size();i++){
            if(val[i]>1){
                if(lpf[i]<val[i]) lpf[i]=val[i];
            }
            u64 cur=lpf[i];
            // this number is (low+i). Compare with prev for n=processed? processed is previous number.
            // We count n=processed if prev_lpf < cur, provided processed>=1 and processed+1=low+i
            if(low+i == processed+1){
                if(prev_lpf < cur){ count++; if(getenv("LIST")) printf("%llu\n",(unsigned long long)(processed)); }
                prev_lpf=cur;
                processed=low+i;
                while(ci<cps.size() && processed>=cps[ci]+1){
                    fprintf(stderr,"checkpoint %llu: count=%llu (processed=%llu)\n",(unsigned long long)cps[ci],(unsigned long long)count,(unsigned long long)processed);
                    ci++;
                }
            } else {
                // gap? shouldn't happen
            }
        }
        low=high+1;
        // free
    }
    // final: if processed < N+1, cannot count last n=N (needs P(N+1) not computed). We computed up to N only. Count for n<=N-1. For n=N need P(N+1). If user wants <=N, compute N+1. We'll note. To get count <=N, run with N+1. Here output count for n with n+1<=N i.e. n<=N-1.
    printf("X=%llu count_n_le_X=%llu processed_last=%llu\n",(unsigned long long)X,(unsigned long long)count,(unsigned long long)processed);
    return 0;
}
