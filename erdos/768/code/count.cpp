#include <bits/stdc++.h>
using namespace std;

static int N;
static vector<int> spf;

void sieve(int n) {
    spf.assign(n+1, 0);
    for (int i=2;i<=n;i++){
        if(spf[i]==0){ spf[i]=i; if((long long)i*i<=n) for(int j=i*i;j<=n;j+=i) if(spf[j]==0) spf[j]=i; }
    }
    // ensure 1
    if(n>=1) spf[1]=1;
}

// factor n using spf into distinct primes and exponents
static void factor(int n, vector<pair<int,int>>& fe) {
    fe.clear();
    while(n>1){
        int p=spf[n];
        int e=0;
        while(n%p==0){ n/=p; e++; }
        fe.push_back({p,e});
    }
}

// enumerate divisors recursively
static void genDivs(const vector<pair<int,int>>& fe, int idx, int cur, vector<int>& divs) {
    if(idx==(int)fe.size()){ divs.push_back(cur); return; }
    int p=fe[idx].first; int e=fe[idx].second;
    int pe=1;
    for(int k=0;k<=e;k++){ genDivs(fe, idx+1, cur*pe, divs); pe*=p; }
}

bool inA(int n) {
    if(n==1) return true;
    vector<pair<int,int>> fe;
    factor(n, fe);
    vector<int> divs;
    genDivs(fe, 0, 1, divs);
    // for each prime p, need divisor d>1 with d%p==1
    int k=fe.size();
    vector<char> ok(k, 0);
    for(int d : divs){
        if(d<=1) continue;
        for(int i=0;i<k;i++){
            if(!ok[i] && d % fe[i].first == 1) ok[i]=1;
        }
    }
    for(int i=0;i<k;i++) if(!ok[i]) return false;
    return true;
}

int main(int argc, char** argv) {
    if(argc<2){ fprintf(stderr,"usage: %s N [threads]\n", argv[0]); return 1; }
    N=atoi(argv[1]);
    int threads = (argc>=3)? atoi(argv[2]) : 1;
    if(threads<1) threads=1;
    sieve(N);
    // count
    long long count=0;
    // parallel via std::thread
    vector<thread> ts;
    vector<long long> partial(threads,0);
    auto worker=[&](int tid){
        long long c=0;
        for(int n=1+tid; n<=N; n+=threads){
            if(inA(n)) c++;
        }
        partial[tid]=c;
    };
    for(int t=0;t<threads;t++) ts.emplace_back(worker,t);
    for(auto& t: ts) t.join();
    for(int t=0;t<threads;t++) count+=partial[t];
    // 1 is counted? n=1: worker starts 1+tid; tid0 includes 1. inA(1)=true. Good.
    printf("N=%d count=%lld density=%.12f\n", N, count, (double)count/N);
    return 0;
}
