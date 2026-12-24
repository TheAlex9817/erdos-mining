#include <bits/stdc++.h>
using namespace std;
uint32_t gpf_trial(long long x){ uint32_t best=1; while(x%2==0){best=max(best,2u);x/=2;} for(long long d=3;d*d<=x;d+=2) while(x%d==0){best=max(best,(uint32_t)d);x/=d;} if(x>1) best=max(best,(uint32_t)x); return best; }
int main(){
    // read suffix tsv from stdin
    string line; getline(cin,line);
    int bad=0;
    while(getline(cin,line)){
        if(line.empty()) continue;
        stringstream ss(line); long long n; uint32_t F; ss>>n>>F;
        uint32_t a=gpf_trial(n), b=gpf_trial(n+1);
        uint32_t fc = a>b?a:b;
        if(fc!=F){ bad++; fprintf(stderr,"BAD n=%lld table=%u recomputed=%u\n",n,F,fc);}
    }
    fprintf(stderr,"witness check done bad=%d\n",bad);
    return bad?1:0;
}
