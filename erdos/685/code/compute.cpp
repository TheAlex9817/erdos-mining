#include <bits/stdc++.h>
using namespace std;

static vector<int> sieve_primes(int N){
    vector<char> is(N+1,1);
    is[0]=is[1]=0;
    for(int i=2;(long long)i*i<=N;i++) if(is[i]) for(int j=i*i;j<=N;j+=i) is[j]=0;
    vector<int> ps;
    for(int i=2;i<=N;i++) if(is[i]) ps.push_back(i);
    return ps;
}

// enumerate k in [0,n] whose base-p digits are digitwise <= n's digits
static void mark_nondecreasing(int n, int p, vector<char>& nd){
    // recursive mixed-radix
    // get digits of n base p (least significant)
    vector<int> digs;
    int x=n;
    if(x==0){ digs.push_back(0); }
    else while(x>0){ digs.push_back(x%p); x/=p; }
    // enumerate
    // iterative: product
    int D=digs.size();
    vector<int> cur(D,0);
    // We'll do DFS
    function<void(int,int)> dfs=[&](int pos,int val){
        if(pos==D){ nd[val]=1; return; }
        for(int d=0;d<=digs[pos];d++){
            // value contribution d * p^pos
            // but val already includes lower; just pass
            dfs(pos+1, val + d*(int)pow((double)p,pos));
        }
    };
    // pow may be imprecise; precompute powers
    vector<int> pw(D);
    pw[0]=1; for(int i=1;i<D;i++) pw[i]=pw[i-1]*p;
    // redo dfs with powers
    function<void(int,int)> dfs2=[&](int pos,int val){
        if(pos==D){ nd[val]=1; return; }
        for(int d=0;d<=digs[pos];d++){
            dfs2(pos+1, val + d*pw[pos]);
        }
    };
    dfs2(0,0);
}

int main(int argc,char**argv){
    int N=5000;
    if(argc>1) N=atoi(argv[1]);
    int smallN = (argc>2)? atoi(argv[2]) : 1000; // full table up to smallN
    string outdir = (argc>3)? argv[3] : "results";
    // primes
    auto primes=sieve_primes(N);
    // full table storage for n<=smallN: flattened rows
    // We'll write full table to outdir/full_table_n<=smallN.csv.gz? just csv
    ofstream fulltbl; 
    bool writeFull = (smallN>=0);
    if(writeFull){
        fulltbl.open(outdir+"/full_table_omega.csv");
        // header
        fulltbl << "n,k,omega\n";
    }
    // per-n max
    ofstream permx(outdir+"/per_n_max.csv");
    permx << "n,max_omega,k_first,k_count\n";
    // records
    ofstream rec(outdir+"/records.csv");
    rec << "n,k,omega\n";
    // histogram global
    vector<long long> hist; // index by omega
    hist.assign(1,0); // placeholder
    long long totalPairs=0;
    int globalMax=0;
    // selected asymptotic: handled separately? compute here for n in list
    vector<int> selN;
    // default selected
    for(int n=100;n<=N;n*=2) selN.push_back(n);
    // also some
    // We'll collect selected values in a file
    ofstream sel(outdir+"/selected.csv");
    sel << "n,k,omega,ksum_approx\n";

    for(int n=0;n<=N;n++){
        int m=0;
        // primes <= n
        // find index
        // omega array size n+1
        vector<int> omega;
        if(n==0){ omega.assign(1,0); }
        else omega.assign(n+1,0);
        // primes <= n
        vector<int> P;
        for(int p: primes){ if(p>n) break; P.push_back(p); }
        m=P.size();
        // init omega = m
        for(int k=0;k<=n;k++) omega[k]=m;
        // for each prime, enumerate non-divisible S and decrement
        vector<char> nd;
        for(int p: P){
            nd.assign(n+1,0);
            mark_nondecreasing(n,p,nd);
            for(int k=0;k<=n;k++){
                if(nd[k]) omega[k]--;
            }
        }
        // now omega[k] = number primes dividing C(n,k)
        // per-n max over k=1..n-1
        int mx=0; int first=-1; int cnt=0;
        for(int k=1;k<=n-1;k++){
            if(omega[k]>mx){ mx=omega[k]; first=k; cnt=1; }
            else if(omega[k]==mx && mx>0){ cnt++; }
        }
        // if n small
        if(mx==0 && n>=1){ // all zero? for n=1, k=0,1 ->0
            first=0; cnt=0;
        }
        permx << n << "," << mx << "," << first << "," << cnt << "\n";
        // full table
        if(writeFull && n<=smallN){
            for(int k=0;k<=n;k++){
                fulltbl << n << "," << k << "," << omega[k] << "\n";
            }
        }
        // records
        if(n>=1 && mx>globalMax){
            globalMax=mx;
            // record all k attaining mx? store first and maybe all
            for(int k=1;k<=n-1;k++){
                if(omega[k]==mx) rec << n << "," << k << "," << mx << "\n";
            }
        }
        // histogram update
        for(int k=0;k<=n;k++){
            int v=omega[k];
            if((int)hist.size()<=v) hist.resize(v+1,0);
            hist[v]++;
            totalPairs++;
        }
        // selected asymptotic values
        for(int nn : selN){
            if(n==nn){
                // compute for k = floor(n/2), floor(n/3), floor(sqrt(n)), etc
                vector<int> ks;
                ks.push_back(n/2);
                ks.push_back(n/3);
                ks.push_back((int)sqrt((double)n));
                ks.push_back(n/4);
                for(int k: ks){
                    if(k<1 || k>n-1) continue;
                    // approx k*sum_{k<p<n}1/p
                    double s=0;
                    for(int p: primes){
                        if(p<=k || p>=n) continue;
                        // p in (k,n)
                        s += 1.0/p;
                    }
                    double approx = k*s;
                    sel << n << "," << k << "," << omega[k] << "," << approx << "\n";
                }
            }
        }
        if(n%500==0){
            fprintf(stderr,"done n=%d max=%d\n",n,globalMax);
        }
    }
    // write histogram
    ofstream h(outdir+"/histogram.csv");
    h << "omega,count\n";
    for(size_t v=0;v<hist.size();v++) h << v << "," << hist[v] << "\n";
    // summary
    ofstream summ(outdir+"/summary.txt");
    summ << "N=" << N << "\n";
    summ << "globalMax=" << globalMax << "\n";
    summ << "totalPairs=" << totalPairs << "\n";
    fulltbl.close(); permx.close(); rec.close(); sel.close(); h.close(); summ.close();
    return 0;
}
