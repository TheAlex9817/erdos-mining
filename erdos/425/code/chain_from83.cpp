// Program 1: table F_4(1..Nmax) by induction on n (exhaustive search).
// Relation: disjoint X, Y in A with |X| = |Y| = k in {2,3,4} and equal products. For |A| >= 7 "no relation" is the same as "all
// products of 4 distinct elements are distinct" (Lemma 1 of the paper).
// U_i(n) = integers <= n whose prime factors are among the first i primes. G_i(n) = largest size of a relation-free subset of U_i(n).
// Facts used (proofs in the paper, section 4):
//   (a) G_i(n-1) <= G_i(n) <= G_i(n-1) + 1, and if it grows, every optimal set contains n. Also G_i >= G_{i-1} + 1.
//       So each search asks: is there a relation-free A in U_i(n) with n in A and |A| = G_i(n-1) + 1?
//   (b) for a prime p > sqrt(n) the pattern C = {c : pc in A} may be assumed to have gcd 1 (and it is not empty);
//   (c) primes p, q > sqrt(n) with floor(n/p) = floor(n/q) can be exchanged, so their patterns may be assumed to be in order;
//   (e) a prime p > n/2 has only one multiple and counts 1.
//   The set changed by (b) and (c) has the same size, so by (a) it still contains n.
// Bounds: G_k(n-1) for what is left, and exact tables for the group of integers with the same largest prime.
// Memory: after the primes > sqrt(n), the rest depends only on the multiset of patterns (and on the pending order condition).
// Elements are grouped by largest prime factor; 1 and the 3-smooth integers form one group.
// Usage: chain Nmax [seconds].  stdout: "n F_4(n) : a set of that size" for n = 7..Nmax.  stderr: nodes, times and the values G_i(n).
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <algorithm>
#include <ctime>
#include <unordered_map>
#include <array>
#include <numeric>
using namespace std; typedef unsigned __int128 M; typedef unsigned long long u64; typedef unsigned u32; typedef unsigned char u8;
int n,P; vector<int> ord,ini,fin,pr; int pos[256]; struct R{M s;int y;}; vector<R> rel[130]; int Gp[130],Gn[130];
vector<vector<u8>> tb; int gn; // gn = group of n
static inline M bit(int i){return (M)1<<i;}
// hash table of the products of 4 elements of the current set
const int H=1<<17; u32 tab[H]; static inline int h(u32 p){return (p*2654435761u)>>15;}
static inline bool put(u32 p,vector<int>&un){int i=h(p);while(tab[i]){if(tab[i]==p)return false;i=(i+1)&(H-1);}tab[i]=p;un.push_back(i);return true;}
int act[130],na,goal,top; M sol; long long nodes; vector<int> undo[130]; int pattern[130];
static inline int cap(int g,M av){return tb[g][(u32)((av>>ini[g])&((1u<<(fin[g]-ini[g]))-1))];}
static inline bool prune(int g,M av,int cur){ // av has no decided elements; groups 1 and 2 go together (table 2)
  int s=cur; for(int k=g;k>=2;k--){ s+=cap(k,av); if(s+(k>2?Gp[k-1]:0)<goal)return true; } return false;}
typedef array<unsigned short,12> K; struct HK{size_t operator()(const K&k)const{u64 z=1469598103934665603ULL;for(auto v:k)z=(z^v)*1099511628211ULL;return z^z>>29;}};
unordered_map<K,signed char,HK> memo;
bool dfs(int g,int i,M A,M av,int cur);
bool close_group(int g,M A,M av,int cur){ int p=pr[g-1];
  if(p*p>n){ int pt=0;for(int i=ini[g];i<fin[g];i++)if(A>>i&1)pt|=1<<(ord[i]/p-1); if(g==gn)pt|=1<<(n/p-1);
    if(!pt)return false; {int d=0;for(int q=pt;q;q&=q-1)d=gcd(d,__builtin_ctz(q)+1);if(d!=1)return false;}
    if(g<top&&n/pr[g]==n/p&&pt>pattern[g+1])return false;
    pattern[g]=pt;
    if(g>2){ K k;k.fill(0);int m=0;bool fits=true;for(int j=g;j<=top;j++)if(pattern[j]!=1&&pr[j-1]*2<=n){if(m<10)k[m++]=pattern[j];else fits=false;}
      if(fits){sort(k.begin(),k.begin()+m);k[10]=g;k[11]=(n/pr[g-2]==n/p)?pt:0; int need=goal-cur; auto it=memo.find(k);
        if(it!=memo.end()&&it->second<=need)return false;
        if(dfs(g-1,ini[g-1],A,av,cur))return true; memo[k]=need; return false;}}
  }
  if(g==2){if(cur>=goal){sol=A;return true;}return false;}
  return dfs(g-1,ini[g-1],A,av,cur);}
bool dfs(int g,int i,M A,M av,int cur){ nodes++;
  if(prune(g,av,cur))return false;
  while(i<fin[g]&&!(av>>i&1))i++;
  if(i==fin[g])return close_group(g,A,av,cur);
  { int x=ord[i]; vector<int>&un=undo[cur]; un.clear(); bool ok=true; M B=A|bit(i),av2=av&~bit(i);
    for(const R&r:rel[i])if(!(r.s&~B))av2&=~bit(r.y);
    if(prune(g,av2,cur+1))ok=false;
    if(ok){ for(int a=0;a<na&&ok;a++)for(int b=a+1;b<na&&ok;b++){u32 q=(u32)x*act[a]*act[b];for(int c=b+1;c<na;c++)if(!put(q*act[c],un)){ok=false;break;}}
      act[na++]=x; if(ok&&dfs(g,i+1,B,av2,cur+1))return true; na--; }
    for(int k:undo[cur])tab[k]=0; undo[cur].clear(); }
  return dfs(g,i+1,A,av&~bit(i),cur);}
void relations(){ // k = 2 and 3; k = 4 is seen by the table of products
 for(auto&v:rel)v.clear();
 for(int r=2;r<=3;r++){ vector<pair<int,int>> L;
  for(int a=1;a<=n;a++)for(int b=a+1;b<=n;b++){if(r==2)L.push_back({a*b,a|b<<8});else for(int c=b+1;c<=n;c++)L.push_back({a*b*c,a|b<<8|c<<16});}
  sort(L.begin(),L.end());
  for(size_t i=0,j;i<L.size();i=j){j=i;while(j<L.size()&&L[j].first==L[i].first)j++;
    for(size_t x=i;x<j;x++)for(size_t y=i;y<x;y++){int e[6];for(int k=0;k<r;k++){e[k]=L[x].second>>(8*k)&255;e[r+k]=L[y].second>>(8*k)&255;}
      bool ok=true;for(int a=0;a<2*r&&ok;a++)for(int b=0;b<a&&ok;b++){if(e[a]==e[b])ok=false;
        if(r==3)for(int c=0;c<a&&ok;c++)for(int d=0;d<c;d++)if(c!=b&&d!=b&&e[a]*e[b]==e[c]*e[d])ok=false;}
      if(!ok)continue;
      int q[6];for(int k=0;k<2*r;k++)q[k]=pos[e[k]];sort(q,q+2*r);M s=0;for(int k=0;k<2*r-1;k++)s|=bit(q[k]);
      rel[q[2*r-2]].push_back({s,q[2*r-1]});}}}}
void prepare(){ // position 0 = n; then the groups of p_P, ..., p_3, and (p_2, p_1) together
  pr.clear();for(int p=2;p<=n;p++){bool q=true;for(int d=2;d*d<=p;d++)if(p%d==0)q=false;if(q)pr.push_back(p);} P=pr.size();
  ord.assign(1,n);pos[n]=0;ini.assign(P+2,0);fin=ini;tb.assign(P+2,{});
  int m=n,l=1;for(int k=0;k<P;k++)while(m%pr[k]==0){m/=pr[k];l=k+1;} gn=max(l,2);
  for(int g=P;g>=2;g--){ini[g]=ord.size();vector<int> e;
    for(int x=1;x<n;x++){int y=x,l=1;for(int k=0;k<P;k++)while(y%pr[k]==0){y/=pr[k];l=k+1;} if(max(l,2)==g)e.push_back(x);}
    if(pr[g-1]*pr[g-1]<=n)reverse(e.begin(),e.end());
    for(int x:e){pos[x]=ord.size();ord.push_back(x);}fin[g]=ord.size();}
  relations();
  for(int g=2;g<=P;g++){int m=fin[g]-ini[g];vector<u8>&t=tb[g];t.assign(1u<<m,0);M gm=0;for(int i=ini[g];i<fin[g];i++)gm|=bit(i);
    for(int i=ini[g];i<fin[g];i++)for(auto&r:rel[i])if(!(r.s&~gm)&&(gm>>r.y&1))t[(u32)((r.s|bit(r.y))>>ini[g])]=255;
    for(u32 s=1;s<(1u<<m);s++){bool bad=t[s]==255;u8 b=0;
      for(u32 q=s;q;q&=q-1){u32 z=s&~(q&-q);u8 v=t[z]&127;if(t[z]&128)bad=true;b=max(b,v);}
      t[s]=bad?(b|128):(u8)__builtin_popcount(s);}
    for(auto&z:t)z&=127;}}
int main(int c,char**v){ if(c<2){fprintf(stderr,"usage: chain Nmax [seconds]\n");return 2;}
  int Nm=atoi(v[1]);double lim=c>2?atof(v[2]):1e9;memset(Gp,0,sizeof Gp); auto now=[]{return (double)clock()/CLOCKS_PER_SEC;};
  // Start at n=83 using the logged state (Gp values and one witness).
  { int G83[24]={0,0,7,9,11,13,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32};
    for(int g=2;g<=23;g++) Gp[g]=G83[g]; }
  int F=32; vector<int> W={1,8,9,13,15,17,19,23,25,26,29,31,33,37,41,43,47,49,52,53,59,61,63,64,67,71,73,77,79,80,81,83};
  for(n=84;n<=Nm;n++){ prepare(); memo.clear(); long long tot=0; double t0=now(); if(Gp[P]==0)Gp[P]=Gp[P-1]; memcpy(Gn,Gp,sizeof Gn); vector<int> w;
    if(pr.back()==n){Gn[P]=Gp[P-1]+1;w=W;w.push_back(n);}
    else for(top=gn;top<=P;top++){
      if(pr[top-1]*2>n){Gn[top]=Gn[top-1]+1;if(Gn[top]>Gp[top])w.push_back(pr[top-1]);continue;}
      if(top>gn&&Gn[top-1]+1>Gp[top]){Gn[top]=Gp[top]+1;w.push_back(pr[top-1]);continue;}
      M av=0;for(int g=2;g<=top;g++)for(int i=ini[g];i<fin[g];i++)av|=bit(i);
      goal=Gp[top]+1;nodes=0;na=0;memset(tab,0,sizeof tab);act[na++]=n;
      bool r=dfs(top,ini[top],1,av,1);tot+=nodes;
      if(r){Gn[top]=goal;w.clear();for(int i=0;i<(int)ord.size();i++)if(sol>>i&1)w.push_back(ord[i]);}}
    if(Gn[P]>F){F=Gn[P];W=w;sort(W.begin(),W.end());} memcpy(Gp,Gn,sizeof Gp);
    printf("%d %d :",n,F);for(int x:W)printf(" %d",x);puts("");fflush(stdout);
    fprintf(stderr,"%d %d nodes=%lld dt=%.2f t=%.1f memo=%zu G=",n,F,tot,now()-t0,now(),memo.size());for(int g=2;g<=P&&pr[g-1]*2<=n;g++)fprintf(stderr,"%d,",Gn[g]);fputs("\n",stderr);
    if(now()>lim)break;}
}
