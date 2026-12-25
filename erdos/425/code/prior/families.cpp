// Program 2: F_4(N) for 49 <= N < 121 by families of patterns. It shares no code and no search order with chain.cpp.
// Relation: disjoint X, Y with |X| = |Y| = k in {2,3,4} and equal products (for |A| >= 7: "no relation" = the definition, Lemma 1).
// Core = 7-smooth integers <= N. Large primes q_1 = 11 < ... < q_M (<= N/2): their multiples are q*c with c < 11, so c is 7-smooth.
// Pattern of q: C = {c : qc in A}. Write G_i = largest relation-free set in core + multiples of q_1..q_i, and B_i = G_i - i.
// Shift lemma (paper, section 4): B_i = max(B_{i-1}, max_S V(S) + e(S)), S = {C_1..C_i} a family of patterns with gcd 1, ALL with >= 2
// elements, that fits (sorted maxima <= N/q_j) and has no relation inside; e(S) = sum(|C_j| - 1); V(S) = largest compatible core set.
// All families are listed; S is skipped if min V(subfamilies) + e(S) <= the B_i already known. Primes > N/2 count 1 each.
// Usage: families N [threads] (threads need -fopenmp).   stdout: F_4(N).   stderr: G_i, number of families, times.
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <map>
#include <functional>
#include <set>
#include <string>
#include <algorithm>
#include <ctime>
#include <numeric>
#ifdef _OPENMP
#include <omp.h>
#else
static double omp_get_wtime(){return (double)clock()/CLOCKS_PER_SEC;}
static void omp_set_num_threads(int){}
#endif
using namespace std; typedef unsigned long long u64;
int N; vector<int> core,q; typedef vector<int> Fam; // patterns as masks (bit c-1), in canonical order
static thread_local int stamp[70000],tick=0; // a repeated product of pairs => contains a 2-relation
static bool pair_rep(const int*e,int m){tick++;for(int i=0;i<m;i++)for(int j=0;j<i;j++){int p=e[i]*e[j];if(stamp[p]==tick)return true;stamp[p]=tick;}return false;}
static bool triple_rep(const int*e,int m){int p[60],c=0;for(int i=0;i<m;i++)for(int j=0;j<i;j++)for(int l=0;l<j;l++)p[c++]=e[i]*e[j]*e[l];sort(p,p+c);for(int i=1;i<c;i++)if(p[i]==p[i-1])return true;return false;}
struct Problem{bool impossible; vector<u64> cl;};
// relations with k = 2,3,4 inside U = core + fixed elements, as clauses on the core
vector<u64> Base; // clauses inside the core (empty family)
Problem problem(const vector<int>&fixed,bool withCore){ Problem P;P.impossible=false; vector<pair<int,int>> U; // (value, core index or < 0)
  if(withCore)for(size_t i=0;i<core.size();i++)U.push_back({core[i],(int)i}); int nf=0; for(int x:fixed)U.push_back({x,-1-(nf++)});
  int m=U.size(); struct E{u64 p;u64 a;unsigned f;unsigned char id[4];}; vector<E> L;
  auto add=[&](const int*id,int k){E e{1,0,0,{0,0,0,0}};int w[4];for(int i=0;i<k;i++){w[i]=U[id[i]].first;e.id[i]=id[i];e.p*=U[id[i]].first;if(U[id[i]].second>=0)e.a|=1ULL<<U[id[i]].second;else e.f|=1u<<(-1-U[id[i]].second);}if(withCore&&!fixed.empty()&&!e.f)return; /* q|X => q|Y: only subsets with fixed elements are paired; the relations inside the core come from Base */ if(k==4&&pair_rep(w,4))return;L.push_back(e);};
  if(withCore&&!fixed.empty())P.cl=Base;
  for(int k=2;k<=4;k++){L.clear();int id[4];
    for(id[0]=0;id[0]<m;id[0]++)for(id[1]=id[0]+1;id[1]<m;id[1]++){if(k==2){add(id,2);continue;}
      for(id[2]=id[1]+1;id[2]<m;id[2]++){if(k==3){add(id,3);continue;} for(id[3]=id[2]+1;id[3]<m;id[3]++)add(id,4);}}
    sort(L.begin(),L.end(),[](const E&x,const E&y){return x.p<y.p;});
    for(size_t i=0;i<L.size();i++)for(size_t j=i+1;j<L.size()&&L[j].p==L[i].p;j++)if(!(L[i].a&L[j].a)&&!(L[i].f&L[j].f)){ if(k>2){int w[8];for(int z=0;z<k;z++){w[z]=U[L[i].id[z]].first;w[k+z]=U[L[j].id[z]].first;}if(pair_rep(w,2*k))continue;if(k==4&&triple_rep(w,8))continue;} // redundant: the smaller relation is already there
      u64 c=L[i].a|L[j].a;if(!c){P.impossible=true;return P;}P.cl.push_back(c);}
      }
  sort(P.cl.begin(),P.cl.end());P.cl.erase(unique(P.cl.begin(),P.cl.end()),P.cl.end());
  // absorption by clauses with 1 and 2 elements (they appear only with fixed elements)
  u64 uno=0,adj[64]={0};for(u64 c:P.cl){int w=__builtin_popcountll(c);if(w==1)uno|=c;else if(w==2){int x=__builtin_ctzll(c),y=63-__builtin_clzll(c);adj[x]|=1ULL<<y;adj[y]|=1ULL<<x;}}
  vector<u64> r;for(u64 c:P.cl){int w=__builtin_popcountll(c);bool ab=w>1&&(c&uno);if(w>2)for(u64 z=c;z&&!ab;z&=z-1)if(adj[__builtin_ctzll(z)]&c)ab=true;
     if(!ab)r.push_back(c);}P.cl.swap(r);
  return P;}
// V(S) = largest core set K compatible with the fixed elements S. Exact. "Russian dolls" in the order of the core (3-smooth, 5-smooth,
// 7-smooth; by value in each group): V_i = optimum with the first i core elements; V_i is V_{i-1} or V_{i-1}+1, and then element i is inside.
int fr[2]; // number of 3-smooth and of 5-smooth core elements
struct CoreSearch{ vector<unsigned char> T[3]; // T[g][m] = largest valid subset of the part m of group g (clauses inside the group only)
  bool cut(u64 av,int f){ int a=T[2][av>>fr[1]]; if(a+V[fr[1]]<f)return true; a+=T[1][(av>>fr[0])&((1ULL<<(fr[1]-fr[0]))-1)]; return a+min(V[fr[0]],(int)T[0][av&((1ULL<<fr[0])-1)])<f;}
  void tables(const Problem&P){int n=core.size(),a[4]={0,fr[0],fr[1],n};for(int g=0;g<3;g++){int w=a[g+1]-a[g];u64 M=((1ULL<<w)-1)<<a[g];T[g].assign(1u<<w,0);auto&t=T[g];
     for(u64 c:P.cl)if(!(c&~M))t[c>>a[g]]=128;
     for(unsigned m=1;m<(1u<<w);m++){bool bad=t[m]&128;int b=0;for(unsigned z=m;z;z&=z-1){unsigned char x=t[m&~(z&-z)];if(x&128)bad=true;b=max(b,x&127);}t[m]=bad?128|b:__builtin_popcount(m);}
     for(auto&x:t)x&=127;}}
  vector<vector<pair<u64,u64>>> reg; int V[64]; u64 forbidden; u64 sol; long long nodes;
  bool dfs(u64 av,u64 K,int missing){ nodes++; if(!missing){sol=K;return true;}
    while(av){ int i=63-__builtin_clzll(av); if(V[i+1]<missing||__builtin_popcountll(av)<missing)return false; if(cut(av,missing))return false; av^=1ULL<<i; u64 K2=K|1ULL<<i,a2=av;
      for(auto&r:reg[i])if(!(r.first&~K2))a2&=~r.second;
      if(!cut(a2,missing-1)&&dfs(a2,K2,missing-1))return true; }
    return false;}
  int solve(const Problem&P){int n=core.size();reg.assign(n,{});forbidden=0;nodes=0;tables(P);
    for(u64 c:P.cl){if(!(c&(c-1))){forbidden|=c;continue;}u64 y=c&-c,r=c^y;int s=__builtin_ctzll(r);reg[s].push_back({r,y});} // y = least, s = second least
    for(int&z:V)z=99;V[0]=0;for(int i=0;i<n;i++){V[i+1]=V[i]+1; if(forbidden>>i&1){V[i+1]=V[i];continue;}
      u64 K=1ULL<<i,av=(K-1)&~forbidden;for(auto&r:reg[i])if(!(r.first&~K))av&=~r.second; if(!dfs(av,K,V[i]))V[i+1]=V[i];}
    return V[n];}};
int value(const vector<int>&fixed){double t0=omp_get_wtime();Problem P=problem(fixed,true);if(P.impossible)return -1;CoreSearch*z=new CoreSearch;double t1=omp_get_wtime();int v=z->solve(P);double t2=omp_get_wtime();if(fixed.empty())fprintf(stderr,"  clauses=%zu nodes=%lld V=%d t_rel=%.3f t_search=%.3f\n",P.cl.size(),z->nodes,v,t1-t0,t2-t1);delete z;return v;}
bool assignable(const Fam&S){vector<int> m;for(int c:S)m.push_back(32-__builtin_clz(c));sort(m.rbegin(),m.rend());for(size_t i=0;i<m.size();i++)if(m[i]>N/q[i])return false;return true;}
vector<int> fixed(const Fam&S){ // only the patterns matter: they are assigned in the order of their maxima
  Fam T=S;sort(T.begin(),T.end(),greater<int>());vector<int> r;for(size_t i=0;i<T.size();i++)for(int c=1;c<=20;c++)if(T[i]>>(c-1)&1)r.push_back(q[i]*c);return r;}
int extra(const Fam&S){int e=0;for(int c:S)e+=__builtin_popcount(c)-1;return e;}
int main(int c,char**v){if(c<2||(N=atoi(v[1]))<49||N>=121){fprintf(stderr,"usage: families N [threads], 49 <= N < 121\n");return 2;}omp_set_num_threads(c>2?atoi(v[2]):1);
  for(int x=1;x<=N;x++){int y=x;for(int p:{2,3,5,7})while(y%p==0)y/=p;if(y==1)core.push_back(x);}
  auto gr=[](int x){return x%7==0?2:x%5==0?1:0;};stable_sort(core.begin(),core.end(),[&](int a,int b){return gr(a)<gr(b);});fr[0]=fr[1]=0;for(int x:core){fr[0]+=gr(x)<1;fr[1]+=gr(x)<2;}
  int large=0;for(int p=11;p<=N;p++){bool ok=true;for(int d=2;d*d<=p;d++)if(p%d==0)ok=false;if(ok){if(2*p<=N)q.push_back(p);else large++;}}
  vector<int> pats;for(int m=3;m<(1<<(N/11));m++)if(__builtin_popcount(m)>=2){int d=0;for(int z=m;z;z&=z-1)d=gcd(d,__builtin_ctz(z)+1);if(d==1&&!problem(fixed({m}),false).impossible)pats.push_back(m);}
  double t0=omp_get_wtime(); Base=problem({},true).cl; int B0=value({}); fprintf(stderr,"N=%d core=%zu patterns=%zu G_7=%d t=%.1f\n",N,core.size(),pats.size(),B0,omp_get_wtime()-t0);
  // B_i = max( B_{i-1}, max over families of i non-trivial patterns of V(S)+e(S) );  G_{q_i} = B_i+i  (equality, not only a bound)
  map<Fam,int> ub;ub[{}]=B0; vector<Fam> level{{}}; int Bi=B0;
  for(size_t i=1;i<=q.size();i++){ set<Fam> sig; for(auto&S:level)for(int m:pats){Fam T=S;T.push_back(m);sort(T.begin(),T.end());if(sig.count(T)||!assignable(T))continue;if(!problem(fixed(T),false).impossible)sig.insert(T);}
    vector<Fam> F(sig.begin(),sig.end()),pend; for(auto&S:F){int u=99;for(size_t k=0;k<S.size();k++){Fam T=S;T.erase(T.begin()+k);u=min(u,ub.at(T));}ub[S]=u;if(u+extra(S)>Bi)pend.push_back(S);}
    vector<int> res(pend.size()); Fam best; int newB=Bi;
    #pragma omp parallel for schedule(dynamic,1)
    for(size_t k=0;k<pend.size();k++)res[k]=value(fixed(pend[k]));
    for(size_t k=0;k<pend.size();k++){ub[pend[k]]=res[k];if(res[k]+extra(pend[k])>newB){newB=res[k]+extra(pend[k]);best=pend[k];}} Bi=newB;
    fprintf(stderr,"level %zu p=%d: families=%zu solved=%zu G=%d t=%.1f",i,q[i-1],F.size(),pend.size(),(int)(Bi+i),omp_get_wtime()-t0);
    if(!best.empty()){fprintf(stderr," jump with:");for(int x:fixed(best))fprintf(stderr," %d",x);}fputs("\n",stderr); level=F;}
  fprintf(stderr,"t=%.1f\n",omp_get_wtime()-t0);printf("families F4(%d) = %d\n",N,(int)(Bi+q.size()+large));}
