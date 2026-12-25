#include <algorithm>
#include <cstdint>
#include <iostream>
#include <vector>
#include <numeric>
#include <chrono>
using namespace std;
using I=int64_t;
vector<I> divisors(I n){
    vector<I> d{1};
    for(I p=2;p<=n/p;p+=(p==2?1:2)){
        size_t orig=d.size(); I a=1;
        while(n%p==0){n/=p;a*=p;for(size_t j=0;j<orig;j++)d.push_back(a*d[j]);}
    }
    if(n>1){size_t orig=d.size();for(size_t j=0;j<orig;j++)d.push_back(n*d[j]);}
    sort(d.begin(),d.end());return d;
}
struct Search{
    vector<I> d,p;
    explicit Search(I n):d(divisors(n)),p(d.size()+1){partial_sum(d.begin(),d.end(),p.begin()+1);}
    bool go(int end,I s,int c){
        if(s==0)return true;
        if(c==0||end==0)return false;
        auto it=lower_bound(d.begin(),d.begin()+end,s);
        if(it!=d.begin()+end&&*it==s)return true;
        end=it-d.begin();
        if(c==1||s>p[end]-p[max(0,end-c)])return false;
        if(c==2){
            for(int l=0,r=end-1;l<r;){
                I v=d[l]+d[r];
                if(v==s)return true;
                if(v<s)++l;else --r;
            }
            return false;
        }
        for(int j=end-1;j>=0&&(I)c*d[j]>=s;j--){
            if(s>p[j+1]-p[max(0,j+1-c)])break;
            if(go(j,s-d[j],c-1))return true;
        }
        return false;
    }
    bool reachable(I s,int k){return go(d.size(),s,k);}
};
int main(int argc,char**argv){
    I W=argc>1?stoll(argv[1]):100;
    I n; long long tested=0, rejected=0; chrono::steady_clock::time_point T0=chrono::steady_clock::now();
    vector<I> targets;
    while(cin>>n){ tested++;
        Search S(n);
        bool rej=false;
        for(I i=2;i<=W && i<n;i++){ if(!S.reachable(n-i,7)){rej=true;break;} }
        if(!rej){ for(I i=1;i<=W/10 && i<n;i++){ if(!S.reachable(i,7)){rej=true;break;} } }
        if(!rej){ for(I i=2;i<=50 && i<n && !rej;i++) for(I j=2;j<=W/10;j++){ I s=n/j-i; if(s>0&&s<n && !S.reachable(s,7)){rej=true;break;} } }
        if(rej) rejected++; else { cout<<n<<'\n'; cout.flush(); }
        if(tested%2000==0) fprintf(stderr,"tested=%lld rejected=%lld survivors=%lld time=%.1f\n",tested,rejected,tested-rejected,chrono::duration<double>(chrono::steady_clock::now()-T0).count());
    }
    fprintf(stderr,"DONE tested=%lld rejected=%lld survivors=%lld time=%.2f\n",tested,rejected,tested-rejected,chrono::duration<double>(chrono::steady_clock::now()-T0).count());
}
