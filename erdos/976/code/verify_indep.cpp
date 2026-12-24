#include <bits/stdc++.h>
using namespace std;
typedef unsigned long long u64;
int main(int argc,char**argv){
    int N=atoi(argv[1]);
    // sieve primes up to sqrt(N^2+1) ~ N+1
    int L=N+2;
    vector<char> comp(L+1,0);
    vector<int> primes;
    for(int i=2;i<=L;i++){
        if(!comp[i]){ primes.push_back(i);
            if((long long)i*i<=L) for(long long j=(long long)i*i;j<=L;j+=i) comp[j]=1;
        }
    }
    u64 best=0;
    vector<pair<int,u64>> recs;
    for(int m=1;m<=N;m++){
        u64 v=(u64)m*m+1ULL;
        u64 x=v;
        u64 lp=1;
        for(int p: primes){
            if((u64)p*(u64)p>x) break;
            if(x%p==0){
                lp=max(lp,(u64)p);
                while(x%p==0) x/=p;
            }
        }
        if(x>1) lp=max(lp,x);
        if(lp>best){ best=lp; recs.push_back({m,lp}); }
    }
    // compare to records.csv
    ifstream fin("records.csv");
    string line; getline(fin,line);
    int idx=0; int mism=0;
    while(getline(fin,line)){
        // parse m,p
        size_t c=line.find(',');
        int m=stoi(line.substr(0,c));
        u64 p=stoull(line.substr(c+1));
        if(m>N) break;
        if(idx>=(int)recs.size() || recs[idx].first!=m || recs[idx].second!=p){ mism++; if(mism<10) fprintf(stderr,"mismatch at m=%d ours=%llu file=%llu\n",m, idx<(int)recs.size()?recs[idx].second:0ULL, p); }
        idx++;
    }
    fprintf(stderr,"independent records up to %d: %zu  file records consumed: %d  mismatches: %d  F=%llu\n",N,recs.size(),idx,mism,(unsigned long long)best);
    return 0;
}
