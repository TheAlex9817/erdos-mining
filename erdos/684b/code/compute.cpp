#include <bits/stdc++.h>
using namespace std;

int N;
vector<int> spf;

void sieve_spf(int n){
    spf.assign(n+1,0);
    for(int i=2;i<=n;i++){
        if(spf[i]==0){ spf[i]=i; if((long long)i*i<=n) for(int j=i*i;j<=n;j+=i) if(spf[j]==0) spf[j]=i; }
    }
    for(int i=2;i<=n;i++) if(spf[i]==0) spf[i]=i;
}

vector<int> factorize(int x){
    vector<int> fs;
    while(x>1){ int p=spf[x]; fs.push_back(p); x/=p; }
    return fs;
}

int main(int argc,char**argv){
    N = (argc>1)?atoi(argv[1]):10000;
    sieve_spf(N);
    vector<double> logp(N+1,0.0);
    for(int p=2;p<=N;p++) if(spf[p]==p) logp[p]=log((double)p);

    vector<int> a(N+1,0);
    for(int n=1;n<=N;n++){
        vector<int> v(n+1,0);
        double logu = 0.0;
        int k = 0;
        long long n2 = (long long)n*n;
        bool found=false;
        auto check = [&]()->bool{
            double diff = logu - 2.0*log((double)n);
            if(diff > 1e-7) return true;
            if(diff < -1e-7) return false;
            __int128 prod=1;
            for(int p=2;p<=k;p++){
                if(spf[p]!=p) continue;
                int e=v[p];
                for(int t=0;t<e;t++){ prod*=p; if(prod>n2) return true; }
            }
            return prod > n2;
        };
        for(;;){
            if(check()){ a[n]=k; found=true; break; }
            if(k==n) break;
            int nk = k+1;
            int x = n - k;
            vector<int> fx = factorize(x);
            for(int p: fx){
                if(p<=k) logu += logp[p];
                v[p]++;
            }
            vector<int> fd = factorize(nk);
            for(int p: fd){
                if(p<=k) logu -= logp[p];
                v[p]--;
            }
            if(nk>=2 && spf[nk]==nk){
                logu += (double)v[nk]*logp[nk];
            }
            k = nk;
        }
        if(!found) a[n]=0;
        if(n%1000==0) fprintf(stderr,"done n=%d\n", n);
    }
    string out = (argc>2)?argv[2]:"a_n.txt";
    FILE* f=fopen(out.c_str(),"w");
    for(int n=1;n<=N;n++) fprintf(f,"%d %d\n", n, a[n]);
    fclose(f);
    return 0;
}
