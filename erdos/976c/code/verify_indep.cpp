#include <bits/stdc++.h>
using namespace std;
typedef unsigned long long u64;
typedef __int128 i128;

static u64 mulmod(u64 a,u64 b,u64 m){ return (u64)((i128)a*b%m); }
static u64 powmod(u64 a,u64 e,u64 m){
    u64 r=1%m; a%=m;
    while(e){ if(e&1) r=mulmod(r,a,m); a=mulmod(a,a,m); e>>=1;}
    return r;
}
static bool isPrimeMR(u64 n){
    if(n<2) return false;
    for(u64 p:{2ULL,3ULL,5ULL,7ULL,11ULL,13ULL,17ULL,19ULL,23ULL,29ULL,31ULL,37ULL})
        if(n%p==0) return n==p;
    u64 d=n-1; int s=0; while((d&1)==0){d>>=1;s++;}
    // deterministic for n < 2^64
    for(u64 a:{2ULL,325ULL,9375ULL,28178ULL,450775ULL,9780504ULL,1795265022ULL}){
        if(a%n==0) continue;
        u64 x=powmod(a,d,n);
        if(x==1||x==n-1) continue;
        bool comp=true;
        for(int r=1;r<s;r++){
            x=mulmod(x,x,n);
            if(x==n-1){comp=false;break;}
        }
        if(comp) return false;
    }
    return true;
}
static u64 gcd64(u64 a,u64 b){ while(b){u64 t=a%b;a=b;b=t;} return a; }
static u64 pollard(u64 n){
    if(n%2==0) return 2;
    if(n%3==0) return 3;
    while(true){
        u64 c=rand()% (n-1)+1;
        u64 x=rand()% (n-1)+1, y=x, d=1;
        while(d==1){
            x=(mulmod(x,x,n)+c)%n;
            y=(mulmod(y,y,n)+c)%n;
            y=(mulmod(y,y,n)+c)%n;
            u64 q = x>y? x-y : y-x;
            d=gcd64(q,n);
        }
        if(d!=n) return d;
    }
}
static void factor(u64 n, map<u64,int>& fac){
    if(n==1) return;
    if(isPrimeMR(n)){ fac[n]++; return; }
    u64 d=pollard(n);
    factor(d,fac);
    factor(n/d,fac);
}

int main(int argc,char**argv){
    int N = (argc>1)? atoi(argv[1]) : 10000000;
    string recfile = (argc>2)? argv[2] : "records.csv";
    // load records
    ifstream fin(recfile);
    string line; getline(fin,line);
    vector<pair<int,u64>> recs;
    while(getline(fin,line)){
        if(line.empty()) continue;
        size_t c=line.find(',');
        int m=stoi(line.substr(0,c));
        u64 p=stoull(line.substr(c+1));
        recs.push_back({m,p});
    }
    // 1. running max + primality + divisibility
    u64 best=0; int mism=0;
    for(auto&rp: recs){
        int m=rp.first; u64 p=rp.second;
        if(m>N) break;
        if(!isPrimeMR(p)){ mism++; if(mism<10) fprintf(stderr,"NOT PRIME m=%d p=%llu\n",m,p); }
        u64 v=(u64)m*(u64)m+1ULL;
        if(v % p != 0){ mism++; if(mism<10) fprintf(stderr,"NOT DIVIDES m=%d p=%llu\n",m,p); }
        if(p<=best){ mism++; if(mism<10) fprintf(stderr,"NOT NEW MAX m=%d p=%llu best=%llu\n",m,p,best); }
        else best=p;
    }
    fprintf(stderr,"records=%zu mismatches_basic=%d finalF=%llu\n", recs.size(), mism, (unsigned long long)best);
    // 2. checkpoint F values from records: last record <= 10^k
    vector<int> cps; for(int k=1;k<=8;k++){long long v=1;for(int i=0;i<k;i++)v*=10; if(v<=N) cps.push_back((int)v);}
    if(find(cps.begin(),cps.end(),N)==cps.end()){ cps.push_back(N); sort(cps.begin(),cps.end()); }
    for(int cp: cps){
        u64 F=0;
        for(auto&rp: recs){ if(rp.first<=cp) F=rp.second; else break; }
        fprintf(stderr,"checkpoint %d F=%llu\n",cp,(unsigned long long)F);
    }
    // 3. independent factorization sample of records (every 100th record) + random positions
    int sample_records=0, sample_mism=0;
    size_t rec_stride = max<size_t>(1, recs.size()/5000);
    for(size_t i=0;i<recs.size();i+=rec_stride){
        int m=recs[i].first; u64 p=recs[i].second;
        u64 v=(u64)m*(u64)m+1ULL;
        map<u64,int> fac; factor(v,fac);
        u64 lp=1; for(auto&kv: fac) lp=max(lp,kv.first);
        if(lp!=p){ sample_mism++; if(sample_mism<10) fprintf(stderr,"FACT MISMATCH record m=%d computed=%llu record=%llu\n",m,lp,p); }
        sample_records++;
    }
    fprintf(stderr,"sampled records factored=%d mismatches=%d\n", sample_records, sample_mism);
    // 4. sample positions in new range (every 1000th m from 1000001..N)
    int pos=0, posmism=0;
    // build running F lookup by scanning records
    size_t ri=0; u64 curF= (recs.empty()?0:0);
    // We'll just compute F on the fly
    // Precompute F at each sampled m by advancing record pointer
    int pos_stride = max(1000, (N-1000000)/10000);
    for(int m=1000001; m<=N; m+=pos_stride){
        // advance curF to m
        while(ri<recs.size() && recs[ri].first<=m){ curF=recs[ri].second; ri++; }
        u64 v=(u64)m*(u64)m+1ULL;
        map<u64,int> fac; factor(v,fac);
        u64 lp=1; for(auto&kv: fac) lp=max(lp,kv.first);
        // lp should be <= curF, and if m is a record then lp==curF and m==last record m
        if(lp>curF){ posmism++; if(posmism<10) fprintf(stderr,"SAMPLE EXCEEDS F m=%d lp=%llu F=%llu\n",m,lp,curF); }
        pos++;
    }
    fprintf(stderr,"sampled positions=%d mismatches=%d\n", pos, posmism);
    fprintf(stderr,"VERIFY_DONE basic_mismatches=%d sample_record_mismatches=%d sample_pos_mismatches=%d\n", mism, sample_mism, posmism);
    return (mism+sample_mism+posmism==0)?0:1;
}