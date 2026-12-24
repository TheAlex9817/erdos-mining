#include <bits/stdc++.h>
using namespace std;
int main(int argc,char**argv){
    long long X=atoll(argv[1]);
    vector<int> mu(X+1,0);
    vector<int> primes;
    vector<char> iscomp(X+1,0);
    mu[1]=1;
    for(long long i=2;i<=X;i++){
        if(!iscomp[i]){ primes.push_back((int)i); mu[i]=-1; }
        for(int p:primes){
            long long ip=i*p;
            if(ip>X) break;
            iscomp[ip]=1;
            if(i%p==0){ mu[ip]=0; break; }
            else mu[ip]=-mu[i];
        }
    }
    long long Q=0, prev=-1, sumsq=0, ng=0, maxg=0;
    for(long long i=1;i<=X+1000;i++){
        bool sf;
        if(i<=X) sf = (mu[i]!=0);
        else {
            sf=true; long long n=i; for(long long d=2;d*d<=n;d++){ if(n%(d*d)==0){sf=false;break;} }
        }
        if(!sf) continue;
        if(i<=X) Q++;
        if(prev!=-1 && prev<X){ long long g=i-prev; sumsq+=g*g; ng++; maxg=max(maxg,g); }
        prev=i;
        if(i>X) break;
    }
    printf("X=%lld Q=%lld ng=%lld sumsq=%lld maxgap=%lld\n", X,Q,ng,sumsq,maxg);
    return 0;
}
