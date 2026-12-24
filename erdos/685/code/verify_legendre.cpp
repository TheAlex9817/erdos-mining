#include <bits/stdc++.h>
using namespace std;

static vector<int> sieve_primes(int N){
    vector<char> is(N+1,1); is[0]=is[1]=0;
    for(int i=2;(long long)i*i<=N;i++) if(is[i]) for(int j=i*i;j<=N;j+=i) is[j]=0;
    vector<int> ps; for(int i=2;i<=N;i++) if(is[i]) ps.push_back(i); return ps;
}

static int vp_factorial(int p, int m){
    // v_p(m!)
    long long res=0; long long pk=p;
    while(pk<=m){ res += m/pk; if(pk > (long long)m/p) break; pk*=p; }
    return (int)res;
}

static int omega_legendre(int n,int k, const vector<int>& primes){
    // omega(C(n,k))
    int cnt=0;
    for(int p: primes){
        if(p>n) break;
        int v = vp_factorial(p,n) - vp_factorial(p,k) - vp_factorial(p,n-k);
        if(v>0) cnt++;
    }
    return cnt;
}

int main(int argc,char**argv){
    // mode: verify_range N outcsv  OR  verify_sample N seed
    string mode = argc>1? argv[1] : "range";
    int N = argc>2? atoi(argv[2]) : 60;
    auto primes = sieve_primes(N);
    if(mode=="range"){
        string out = argc>3? argv[3] : "verify_range.csv";
        ofstream f(out);
        f << "n,k,omega\n";
        for(int n=0;n<=N;n++){
            for(int k=0;k<=n;k++){
                f << n << "," << k << "," << omega_legendre(n,k,primes) << "\n";
            }
        }
        // also print max
        int mx=0;
        for(int n=0;n<=N;n++) for(int k=0;k<=n;k++){
            int v=omega_legendre(n,k,primes);
            if(v>mx) mx=v;
        }
        fprintf(stderr,"max up to %d = %d\n",N,mx);
    } else if(mode=="compare"){
        // compare two csv files: file1 file2
        // read both, compare
        string f1=argv[2], f2=argv[3];
        ifstream a(f1), b(f2);
        string la,lb; int mism=0,total=0;
        // skip headers
        getline(a,la); getline(b,lb);
        while(getline(a,la)){
            if(!getline(b,lb)){ fprintf(stderr,"length mismatch\n"); break; }
            if(la!=lb){ mism++; if(mism<20) fprintf(stderr,"MISMATCH: %s vs %s\n",la.c_str(),lb.c_str()); }
            total++;
        }
        fprintf(stderr,"compared %d lines, mismatches=%d\n",total,mism);
    }
    return 0;
}
