// Exact 7-layer bitset coverage check for practical n.
// Layer j = integers representable as sum of at most j distinct divisors of n (in [0,n]).
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <vector>
#include <numeric>
using namespace std;
using U=uint64_t; using I=int64_t;
vector<I> divs(I n){
    vector<I> d{1};
    for(I p=2;p<=n/p;p+=(p==2?1:2)){
        size_t o=d.size(); I a=1;
        while(n%p==0){n/=p;a*=p;for(size_t j=0;j<o;j++)d.push_back(a*d[j]);}
    }
    if(n>1){size_t o=d.size();for(size_t j=0;j<o;j++)d.push_back(n*d[j]);}
    sort(d.begin(),d.end()); return d;
}
int main(int argc,char**argv){
    if(argc<2){cerr<<"usage: cover2 N [k] [cap]\n";return 2;}
    I n=stoll(argv[1]);
    int k=argc>2?stoi(argv[2]):7;
    I cap=argc>3?stoll(argv[3]):n;
    if(cap<1||cap>n||k<1||k>7){cerr<<"bad args\n";return 3;}
    auto t0=chrono::steady_clock::now();
    auto ds=divs(n);
    size_t words=(size_t)(cap/64)+1;
    unsigned rem=63-(unsigned)(cap%64);
    U tail=(rem==64?~U(0):(~U(0))>>rem);
    if(cap%64==63) tail=~U(0);
    vector<vector<U>> seen(k+1, vector<U>(words,0));
    for(int j=0;j<=k;j++) seen[j][0]=1;
    vector<size_t> L(k+1,0), R(k+1,0);
    U ALL=~U(0);
    for(I d:ds){
        if(d>cap) break;
        size_t s=(size_t)(d>>6); unsigned b=(unsigned)(d&63);
        for(int j=k;j>=1;j--){
            auto* x=seen[j].data(); auto* y=seen[j-1].data();
            size_t lr=R[j-1];
            size_t hi=min(words-1, lr+s+(b!=0));
            size_t begin=max(s,L[j]);
            if(begin<=hi){
                if(b==0){ for(size_t i=begin;i<=hi;i++) x[i]|=y[i-s]; }
                else{
                    if(begin==s){ x[begin]|=y[0]<<b; begin++; }
                    size_t end=min(hi,lr+s);
                    if(begin<=end) for(size_t i=begin;i<=end;i++) x[i]|=(y[i-s]<<b)|(y[i-s-1]>>(64-b));
                    if(hi>lr+s && hi>=begin) x[hi]|=y[lr]>>(64-b);
                }
            }
            if(hi>R[j]) R[j]=hi;
            while(L[j]+1<words && x[L[j]]==ALL) L[j]++;
        }
    }
    struct Stat { long long pop, first, last; };
    auto bits=[&](int j)->Stat{
        // count reached in [0,cap]; first/last missing target in [1,cap]
        long long pop=0; long long first=-1, last=-1;
        auto& v=seen[j];
        for(size_t i=0;i<words;i++){
            U cur=v[i];
            if(i==words-1) cur&=tail;
            pop+=__builtin_popcountll(cur);
            U missing=(~cur);
            if(i==0) missing&=~1ULL; // exclude 0
            if(i==words-1) missing&=tail;
            if(missing){
                if(first<0) first=(long long)(i*64+__builtin_ctzll(missing));
                last=(long long)(i*64+63-__builtin_clzll(missing));
            }
        }
        return {pop,first,last};
    };
    vector<Stat> st(k+1);
    for(int j=0;j<=k;j++) st[j]=bits(j);
    // exact distribution of minimum required count over targets 1..cap
    cout<<"distribution_min_count:";
    for(int j=1;j<=k;j++){
        long long exact=st[j].pop-st[j-1].pop;
        cout<<" "<<j<<":"<<exact;
    }
    cout<<"\n";
    long long uncovered_k=cap-(st[k].pop-1);
    long long uncovered_k1=cap-(st[k-1].pop-1);
    double secs=chrono::duration<double>(chrono::steady_clock::now()-t0).count();
    cout<<"n="<<n<<" cap="<<cap<<" k="<<k<<" divisors="<<ds.size()
        <<" reached"<<k<<"="<<st[k].pop<<" uncovered"<<k<<"(1..cap)="<<uncovered_k
        <<" first_gap"<<k<<"="<<st[k].first<<" last_gap"<<k<<"="<<st[k].last
        <<" uncovered"<<(k-1)<<"="<<uncovered_k1
        <<" first_gap"<<(k-1)<<"="<<st[k-1].first
        <<" last_gap"<<(k-1)<<"="<<st[k-1].last
        <<" secs="<<secs<<endl;
    return 0;
}
