#include <bits/stdc++.h>
using namespace std;
typedef unsigned long long u64;
typedef unsigned int u32;

static bool isPrimeMR(u64 n){
    if(n<2) return false;
    for(u64 p: {2ULL,3ULL,5ULL,7ULL,11ULL,13ULL,17ULL,19ULL,23ULL,29ULL,31ULL,37ULL}){
        if(n%p==0) return n==p;
    }
    u64 d=n-1; int s=0;
    while((d&1)==0){d>>=1;s++;}
    // deterministic for n < 3.3e24 with these bases
    for(u64 a: {2ULL,3ULL,5ULL,7ULL,11ULL,13ULL,17ULL}){
        if(a%n==0) continue;
        u64 x=1, base=a%n, e=d;
        while(e){ if(e&1) x=__int128(x)*base%n; base=__int128(base)*base%n; e>>=1;}
        if(x==1||x==n-1) continue;
        bool comp=true;
        for(int r=1;r<s;r++){
            x=__int128(x)*x%n;
            if(x==n-1){comp=false;break;}
        }
        if(comp) return false;
    }
    return true;
}

u64 modpow(u64 a,u64 e,u64 m){
    u64 r=1%m; a%=m;
    while(e){ if(e&1) r=__int128(r)*a%m; a=__int128(a)*a%m; e>>=1;}
    return r;
}

// Legendre symbol (a/p) for odd prime p
int legendre(u64 a,u64 p){
    u64 r=modpow(a,(p-1)/2,p);
    if(r==p-1) return -1;
    return 1;
}

// find sqrt of -1 mod p, p%4==1
u64 sqrtMinus1(u64 p){
    // find non-residue g
    u64 g=2;
    while(legendre(g,p)!=-1) g++;
    return modpow(g,(p-1)/4,p);
}

int main(int argc,char**argv){
    int N = 1000000;
    if(argc>1) N=atoi(argv[1]);
    // sieve primes up to N
    vector<char> comp(N+1,0);
    vector<int> primes;
    primes.reserve(78498);
    for(int i=2;i<=N;i++){
        if(!comp[i]){
            primes.push_back(i);
            if((long long)i*i<=(long long)N)
                for(long long j=(long long)i*i;j<=N;j+=i) comp[j]=1;
        }
    }
    vector<u64> val(N+1);
    for(int m=1;m<=N;m++) val[m]=(u64)m*m+1ULL;
    vector<u64> maxpf(N+1,1);
    // p=2
    // root 1 mod 2
    for(int m=1;m<=N;m+=2){
        while((val[m]&1ULL)==0){ val[m]>>=1; maxpf[m]=2; }
    }
    // p%4==1 primes
    for(int p: primes){
        if(p==2) continue;
        if(p%4!=1) continue;
        if((long long)p*p > (long long)N*N+1) {} // still process; primes up to N
        u64 r = sqrtMinus1((u64)p);
        u64 r2 = p - r;
        // loop residue classes
        for(int idx=0; idx<2; idx++){
            u64 start = (idx==0)? r : r2;
            // find first m>=1 with m% p == start
            // start in [1,p-1]
            for(long long m = (long long)start; m<=N; m += p){
                if(m<1) continue;
                while(val[m] % p == 0){ val[m]/=p; maxpf[m]=p; }
            }
        }
    }
    // remaining val[m] >1 is prime
    for(int m=1;m<=N;m++){
        if(val[m]>1){
            // verify prime
            maxpf[m]=val[m];
        }
    }
    // running max F and records
    u64 best=0;
    // m=1: val was 2
    vector<pair<int,u64>> records;
    for(int m=1;m<=N;m++){
        if(maxpf[m]>best){
            best=maxpf[m];
            records.push_back({m,best});
        }
    }
    // checkpoints
    vector<int> cps;
    for(int k=1;k<=6;k++){
        int v=1; for(int i=0;i<k;i++) v*=10;
        if(v<=N) cps.push_back(v);
    }
    // compute F at checkpoint = best up to that N
    // recompute cumulative
    ofstream fout("F_values.txt");
    {
        u64 b=0; int ci=0;
        for(int m=1;m<=N;m++){
            if(maxpf[m]>b) b=maxpf[m];
            if(ci<(int)cps.size() && m==cps[ci]){
                fout << m << " " << b << "\n";
                ci++;
            }
        }
    }
    fout.close();
    ofstream rout("records.csv");
    rout << "m,prime\n";
    for(auto&pr: records) rout << pr.first << "," << pr.second << "\n";
    rout.close();
    // summary to stderr
    fprintf(stderr,"N=%d records=%zu last F=%llu\n", N, records.size(), (unsigned long long)best);
    return 0;
}