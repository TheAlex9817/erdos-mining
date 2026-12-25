// Adapted from OEIS A186736 C++ program by Orson Wang (linked Feb 5 2026).
// Reads one n from stdin, prints G(n).
#include<bits/stdc++.h>
using namespace std;
typedef long long ll;

ll n;
vector<ll> smallp,bigp;

struct graph{
    ll n,S,T,maxFlow,minCost;
    struct edge{ll v,w,c,nxt;} e[2000005*2];
    ll hd[200005],nE=1;
    void add(ll u,ll v,ll w,ll c){ e[++nE]=(edge){v,w,c,hd[u]}; hd[u]=nE; }
    void addd(ll u,ll v,ll w,ll c){ add(u,v,w,c); add(v,u,-w,0); }
    ll dst[200005],pre[200005],flow[200005];
    bool vst[200005];
    bool spfa(){
        memset(dst,0x3f,sizeof(dst));
        queue<ll> q;
        q.push(S),dst[S]=0,flow[S]=LLONG_MAX,flow[T]=0;
        while(q.size()){
            ll u=q.front(); q.pop(); vst[u]=0;
            for(ll i=hd[u];i;i=e[i].nxt){
                ll v=e[i].v,w=e[i].w,c=e[i].c;
                if(!c||dst[v]<=dst[u]+w) continue;
                dst[v]=dst[u]+w;
                flow[v]=min(c,flow[u]);
                pre[v]=i;
                if(!vst[v]) q.push(v),vst[v]=1;
            }
        }
        return flow[T]>0;
    }
    void update(){
        maxFlow+=flow[T];
        minCost+=flow[T]*dst[T];
        for(ll u=T;u!=S;u=e[pre[u]^1].v)
            e[pre[u]].c-=flow[T],e[pre[u]^1].c+=flow[T];
    }
    pair<ll,ll> ans(){
        maxFlow=0,minCost=0;
        while(spfa()) update();
        return {maxFlow,minCost};
    }
    void set(ll _,ll __,ll ___){ n=_; S=__; T=___; }
    void clear(){ nE=1; for(ll i=1;i<=n;i++) hd[i]=0; }
}g;

bool isprime(ll x){ if(x<2) return false; for(ll i=2;i*i<=x;i++) if(x%i==0) return false; return true; }

int main(int argc,char**argv){
    if(argc>1) n=stoll(argv[1]); else { if(!(cin>>n)) return 0; }
    if(n==1){ cout<<1<<"\n"; return 0;}
    ll sum=1;
    for(ll i=2;i<=n;i++) if(isprime(i)){
        if(i*i<=n) smallp.push_back(i);
        else { bigp.push_back(i); sum+=i; }
    }
    ll sz=smallp.size()+bigp.size();
    g.set(sz+2,sz+1,sz+2);
    g.clear();
    for(ll i=0;i<(ll)smallp.size();i++){ g.addd(sz+1,i+1,0,1); g.addd(i+1,sz+2,0,1); }
    for(ll i=0;i<(ll)bigp.size();i++) g.addd(smallp.size()+i+1,sz+2,0,1);
    for(ll i=0;i<(ll)smallp.size();i++){
        ll fi=1; while(fi*smallp[i]<=n) fi*=smallp[i];
        sum+=fi;
        for(ll j=0;j<(ll)bigp.size();j++){
            ll fij=bigp[j]; while(fij*smallp[i]<=n) fij*=smallp[i];
            if(fij>fi+bigp[j]) g.addd(i+1,smallp.size()+j+1,fi+bigp[j]-fij,1);
        }
    }
    auto r=g.ans();
    cout<<sum-r.second<<"\n";
    return 0;
}
