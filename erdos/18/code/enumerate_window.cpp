#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <map>
#include <numeric>
#include <stdexcept>
#include <vector>
using namespace std;
using I=uint64_t;
using W=__uint128_t;
using F=vector<pair<I,int>>;
I cap=0, lower=0, tried=0, accepted_completions=0;
int k=7;
array<I,9> visits{};
vector<int> primes;
map<I,int> out;
F factor(I n){F f;for(I p:primes){if(p*p>n)break;if(n%p==0){int e=0;do{n/=p;++e;}while(n%p==0);f.emplace_back(p,e);}}if(n>1) f.emplace_back(n,1); return f;}
vector<I> divisors(const F& f){vector<I> ds{1};for(auto [p,e]:f){size_t old=ds.size();I pow=1;for(int j=0;j<e;++j){pow*=p;for(size_t i=0;i<old;++i)ds.push_back(pow*ds[i]);}}return ds;}
bool practical(I n){if(n==1)return true; if(n%2)return false; W sigma=1;for(auto [p,e]:factor(n)){if(p>sigma+1)return false;W pow=1,s=1;for(int j=0;j<e;++j){pow*=p;s+=pow;}sigma*=s;}return true;}
void tree(int r,I prev,I L,I A,int depth){
    ++visits[depth];
    I tlo=max(I(1),(lower+L-1)/L), thi=min(cap/L,I((W(L)+1)/A));
    if (tlo<=thi && W(2)*L>=W(A)*(prev+1)) {
        ++tried;
        auto accept=[&](I D, I t){
            if(gcd(D,t)!=1 || W(L/D)*t<=prev)return;
            ++accepted_completions;
            I n=L*t;
            auto [j,fresh]=out.try_emplace(n,depth+1);
            if(!fresh) j->second=min(j->second,depth+1);
        };
        if(thi-tlo<64){
            for(I t=tlo;t<=thi;++t){I D=A*t-1;if(D && L%D==0)accept(D,t);}
        }else for(I D:divisors(factor(L))){
            if((D+1)%A)continue;
            I t=(D+1)/A;
            if(t>=tlo && t<=thi)accept(D,t);
        }
    }
    if(r==1)return;
    I lo=max(prev+1,L/A+1), hi=min(cap,I(W(r+1)*L/A));
    for(I q=lo;q<=hi;++q){
        I g=gcd(L,q),t=q/g;
        if(t>cap/L)continue;
        tree(r-1,q,L*t,A*t-L/g,depth+1);
    }
}
int main(int argc,char**argv){
    if(argc!=4) throw runtime_error("usage: window k low high");
    k=stoi(argv[1]);lower=stoull(argv[2]);cap=stoull(argv[3]);
    if(k<1||k>8||lower<1||cap<lower||cap>1000000000000ULL) throw runtime_error("outside supported range");
    for(int j=2;I(j)*j<=cap;++j){bool b=true;for(I p:primes){if(p*p>I(j))break;if(j%p==0){b=false;break;}}if(b)primes.push_back(j);}
    if(lower==1)out[1]=0;
    tree(k,1,1,1,0);
    size_t npr=0;
    for(auto [n,r]:out){bool p=practical(n); npr+=p;cout<<n<<'\t'<<r<<'\t'<<p<<'\n';}
    cerr<<"k="<<k<<" low="<<lower<<" high="<<cap<<" distinct="<<out.size()<<" practical="<<npr<<" completions="<<accepted_completions<<" closure_prefixes="<<tried<<" visits=";
    for(int i=0;i<k;++i)cerr<<' '<<visits[i];
    cerr<<'\n';
}
