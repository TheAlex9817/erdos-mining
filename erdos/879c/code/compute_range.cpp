// Batch version of adapted OEIS A186736 fast MCMF algorithm.
// Usage: compute_range START END
#include<bits/stdc++.h>
using namespace std;
typedef long long ll;

static ll solve_one(ll n){
    if(n==1) return 1;
    vector<ll> smallp,bigp;
    ll sum=1;
    for(ll i=2;i<=n;i++){
        bool prime=true;
        if(i<2) prime=false;
        for(ll d=2;d*d<=i;d++) if(i%d==0){prime=false;break;}
        if(!prime) continue;
        if(i*i<=n) smallp.push_back(i);
        else { bigp.push_back(i); sum+=i; }
    }
    // lightweight graph with dynamic vectors
    struct Edge{ll v,w,c;};
    vector<Edge> edges;
    vector<vector<int>> hd;
    int Nnodes = smallp.size()+bigp.size()+3;
    hd.assign(Nnodes+1,{});
    auto add=[&](ll u,ll v,ll w,ll c){ edges.push_back({v,w,c}); hd[u].push_back(edges.size()-1); };
    auto addd=[&](ll u,ll v,ll w,ll c){ add(u,v,w,c); add(v,u,-w,0); };
    int Ssize=smallp.size(), Bsize=bigp.size();
    int SRC=0, SNK=Ssize+Bsize+1;
    auto add_edge=[&](int u,int v,ll w,ll c){ edges.push_back({v,w,c}); hd[u].push_back(edges.size()-1); };
    auto add_paired=[&](int u,int v,ll w,ll c){ add_edge(u,v,w,c); add_edge(v,u,-w,0); };
    for(int i=0;i<Ssize;i++){ add_paired(SRC,i+1,0,1); add_paired(i+1,SNK,0,1); }
    for(int i=0;i<Bsize;i++) add_paired(Ssize+i+1,SNK,0,1);
    for(int i=0;i<Ssize;i++){
        ll fi=1; while(fi*smallp[i]<=n) fi*=smallp[i];
        sum+=fi;
        for(int j=0;j<Bsize;j++){
            ll fij=bigp[j]; while(fij*smallp[i]<=n) fij*=smallp[i];
            if(fij>fi+bigp[j]) add_paired(i+1,Ssize+j+1,fi+bigp[j]-fij,1);
        }
    }
    // MCMF SPFA
    vector<ll> dst(Nnodes+1), pre(Nnodes+1), flow(Nnodes+1);
    vector<char> inq(Nnodes+1,0);
    ll maxFlow=0,minCost=0;
    while(true){
        fill(dst.begin(),dst.end(),LLONG_MAX/4);
        fill(flow.begin(),flow.end(),0);
        queue<int> q;
        q.push(SRC); dst[SRC]=0; flow[SRC]=LLONG_MAX;
        inq[SRC]=1;
        while(!q.empty()){
            int u=q.front(); q.pop(); inq[u]=0;
            for(int ei: hd[u]){
                int v=edges[ei].v; ll w=edges[ei].w; ll c=edges[ei].c;
                if(c<=0 || dst[v]<=dst[u]+w) continue;
                dst[v]=dst[u]+w;
                flow[v]=min(c,flow[u]);
                pre[v]=ei;
                if(!inq[v]){ q.push(v); inq[v]=1; }
            }
        }
        if(flow[SNK]==0) break;
        maxFlow+=flow[SNK];
        minCost+=flow[SNK]*dst[SNK];
        for(int u=SNK;u!=SRC;){
            int ei=pre[u];
            int pu=edges[ei^1].v; // reverse edge's v is original u? Need handle paired indexing not xor 1 because edges not adjacent? 
            // We didn't guarantee paired adjacency? add_paired adds two edges consecutively, so ei^1 works if ei even? Actually first edge index e, second e+1; xor 1 works for consecutive. But edges vector may have non-paired? all adds paired, yes.
            edges[ei].c-=flow[SNK];
            edges[ei^1].c+=flow[SNK];
            u=pu;
        }
    }
    (void)maxFlow;
    return sum-minCost;
}

int main(int argc,char**argv){
    ll start=1,end=100;
    if(argc>1) start=stoll(argv[1]);
    if(argc>2) end=stoll(argv[2]);
    for(ll n=start;n<=end;n++){
        cout<<n<<" "<<solve_one(n)<<"\n";
    }
    return 0;
}
