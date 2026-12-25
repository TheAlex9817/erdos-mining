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

int legendre(u64 a,u64 p){
    u64 r=modpow(a,(p-1)/2,p);
    if(r==p-1) return -1;
    return 1;
}

u64 sqrtMinus1(u64 p){
    u64 g=2;
    while(legendre(g,p)!=-1) g++;
    return modpow(g,(p-1)/4,p);
}

int main(int argc,char**argv){
    int N = 10000000;
    if(argc>1) N=atoi(argv[1]);
    if(N<1){fprintf(stderr,"N must be >=1\n");return 1;}
    // sieve primes up to N
    vector<char> comp(N+1,0);
    vector<int> primes;
    primes.reserve(700000);
    for(int i=2;i<=N;i++){
        if(!comp[i]){
            primes.push_back(i);
            if((long long)i*i<=(long long)N)
                for(long long j=(long long)i*i;j<=N;j+=i) comp[j]=1;
        }
    }
    vector<u64> val(N+1);
    for(int m=1;m<=N;m++) val[m]=(u64)m*(u64)m+1ULL;
    vector<u64> maxpf(N+1,1);
    // p=2
    for(int m=1;m<=N;m+=2){
        while((val[m]&1ULL)==0){ val[m]>>=1; maxpf[m]=2; }
    }
    // p%4==1 primes
    for(int p: primes){
        if(p==2) continue;
        if(p%4!=1) continue;
        u64 r = sqrtMinus1((u64)p);
        u64 r2 = (u64)p - r;
        for(int idx=0; idx<2; idx++){
            u64 start = (idx==0)? r : r2;
            for(long long m = (long long)start; m<=N; m += p){
                if(m<1) continue;
                while(val[m] % p == 0){ val[m]/=p; maxpf[m]=p; }
            }
        }
    }
    // remaining val[m] >1 is a single prime > N
    for(int m=1;m<=N;m++){
        if(val[m]>1){
            if(!isPrimeMR(val[m])){
                fprintf(stderr,"ERROR: composite remainder at m=%d: %llu\n",m,(unsigned long long)val[m]);
                return 2;
            }
            maxpf[m]=val[m];
        }
    }
    // checkpoints 10^k
    vector<int> cps;
    for(int k=1;k<=8;k++){
        long long v=1; for(int i=0;i<k;i++) v*=10;
        if(v<=N) cps.push_back((int)v);
    }
    // F values
    if(find(cps.begin(),cps.end(),N)==cps.end()){ cps.push_back(N); sort(cps.begin(),cps.end()); }
    ofstream fout("F_values.txt");
    {
        u64 b=0; size_t ci=0;
        for(int m=1;m<=N;m++){
            if(maxpf[m]>b) b=maxpf[m];
            if(ci<cps.size() && m==cps[ci]){
                fout << m << " " << b << "\n";
                ci++;
            }
        }
    }
    fout.close();
    // records
    ofstream rout("records.csv");
    rout << "m,prime\n";
    u64 best=0;
    size_t nrec=0;
    for(int m=1;m<=N;m++){
        if(maxpf[m]>best){
            best=maxpf[m];
            rout << m << "," << best << "\n";
            nrec++;
        }
    }
    rout.close();
    fprintf(stderr,"N=%d primes=%zu records=%zu last F=%llu\n", N, primes.size(), nrec, (unsigned long long)best);
    return 0;
}