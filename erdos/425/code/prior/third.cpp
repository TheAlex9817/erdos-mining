// Program 3: upper bound F_4(N) <= v. It reads the minimal relations written by minrel.cpp. No gcd reduction, no shift lemma, and no
// earlier value of F_4 or G_i.
// "Medium" primes p: sqrt(N) < p <= N/2. Pattern C_p = {c : pc in A}. Core: integers <= N without prime factor > sqrt(N).
// Fact 1: a solitary multiple of p is replaced by p, and if p has no multiple in A, p is added. So each pattern is {1} or has >= 2
// elements (with any gcd). Fact 2: whether A has a relation depends only on the core part and on the multiset of patterns.
// The program lists ALL multisets S of patterns with >= 2 elements that fit and have no relation inside (the other primes have {1}) and
// decides by exhaustive search if there is a core set of size >= v + 1 - (medium primes) - (primes > N/2) - e(S), e(S) = sum(|C| - 1).
// Usage: third N v file
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <algorithm>
#include <map>
#include <unordered_map>
#include <numeric>
#include <ctime>
using namespace std; typedef unsigned long long u; typedef vector<u> C;
int N,v,nc,gr[5],ng; vector<int> core,med; int idc[200],idf[200]; 
vector<pair<u,vector<u>>> groups; // by the non-core part
long long nodes=0;
static bool sub(u a,u b){return !(a&~b);}
struct Res{ vector<unsigned char>T[4]; vector<vector<pair<u,u>>> reg; int V[65]; u forbidden; u sol;
  void load(const vector<u>&cl){ reg.assign(nc,{});forbidden=0;for(int g=0;g<ng;g++){int w=gr[g+1]-gr[g];T[g].assign(1u<<w,0);}
    for(u c:cl){ if(!(c&(c-1))){forbidden|=c;} else {u y=c&-c,r=c^y;reg[__builtin_ctzll(r)].push_back({r,y});}
      for(int g=0;g<ng;g++){u M=((1ULL<<(gr[g+1]-gr[g]))-1)<<gr[g];if(sub(c,M))T[g][c>>gr[g]]=255;}}
    for(int g=0;g<ng;g++){auto&t=T[g];for(unsigned m=1;m<t.size();m++){bool bad=t[m]==255;int b=0;if(!bad){for(unsigned z=m;z;z&=z-1)if(t[m&~(z&-z)]>=64){bad=true;break;}}
        if(!bad){t[m]=__builtin_popcount(m);continue;} for(unsigned z=m;z;z&=z-1)b=max(b,(int)(t[m&~(z&-z)]&63));t[m]=64|b;} for(auto&x:t)x&=63;}}
  bool prune(u av,int f){int s=0;for(int g=ng-1;g>=0;g--){if(s+V[gr[g+1]]<f)return true;s+=T[g][(av>>gr[g])&((1ULL<<(gr[g+1]-gr[g]))-1)];}return s<f;}
  bool dfs(u av,u K,int f){nodes++;if(!f){sol=K;return true;}
    while(av){int i=63-__builtin_clzll(av);if(V[i+1]<f||prune(av,f))return false;av^=1ULL<<i;u K2=K|1ULL<<i,a=av;
      for(auto&r:reg[i])if(sub(r.first,K2))a&=~r.second;
      if((f==1||!prune(a,f-1))&&dfs(a,K2,f-1))return true;}
    return false;}
  void dolls(){for(int&z:V)z=99;V[0]=0;for(int i=0;i<nc;i++){V[i+1]=V[i]+1;if(forbidden>>i&1){V[i+1]=V[i];continue;}u K=1ULL<<i,a=(K-1)&~forbidden;for(auto&r:reg[i])if(sub(r.first,K))a&=~r.second;if(!dfs(a,K,V[i]))V[i+1]=V[i];}}
};
vector<u> clauses(u F,bool&imp){vector<u> r;imp=false;for(auto&g:groups)if(sub(g.first,F)){for(u c:g.second){if(!c){imp=true;return r;}r.push_back(c);}}
  sort(r.begin(),r.end(),[](u a,u b){int x=__builtin_popcountll(a),y=__builtin_popcountll(b);return x!=y?x<y:a<b;});r.erase(unique(r.begin(),r.end()),r.end());
  // absorption by clauses with 1 and 2 elements
  u uno=0;vector<u> ad(64,0),q;for(u c:r){int w=__builtin_popcountll(c);if(w==1)uno|=c;if(w==2){int a=__builtin_ctzll(c),b=63-__builtin_clzll(c);ad[a]|=1ULL<<b;ad[b]|=1ULL<<a;}}
  for(u c:r){int w=__builtin_popcountll(c);bool x=w>1&&(c&uno);if(w>2)for(u z=c;z&&!x;z&=z-1)if(ad[__builtin_ctzll(z)]&c)x=true;if(!x)q.push_back(c);}return q;}
u fixed(vector<int> S){sort(S.rbegin(),S.rend());u F=0;for(size_t i=0;i<S.size();i++)for(int c=1;c<=N/med[0];c++)if(S[i]>>(c-1)&1){if(med[i]*c>N)return ~0ULL;F|=1ULL<<idf[med[i]*c];}return F;}
int main(int ac,char**av){if(ac<4){fprintf(stderr,"usage: third N v file\n");return 2;}N=atoi(av[1]);v=atoi(av[2]);double t0=(double)clock()/CLOCKS_PER_SEC;
  auto prime=[](int p){if(p<2)return false;for(int d=2;d*d<=p;d++)if(p%d==0)return false;return true;};int big=0;
  memset(idc,-1,sizeof idc);memset(idf,-1,sizeof idf);
  for(int p=2;p<=N;p++)if(prime(p)&&p*p>N){if(2*p<=N)med.push_back(p);else big++;}
  int nf=0;for(int x=1;x<=N;x++){int g=0;for(int p=2;p<=x;p++)if(x%p==0&&prime(p))g=p;if(g*g<=N)core.push_back(x);else if(2*g<=N)idf[x]=nf++;}
  // order of the core: by largest prime (3-smooth, 5, 7), then by value
  auto mp=[](int x){int g=1;for(int p=2;p<=x;p++)while(x%p==0){x/=p;g=p;}return max(g,3);};
  stable_sort(core.begin(),core.end(),[&](int a,int b){return mp(a)<mp(b);});nc=core.size();gr[0]=0;ng=0;
  for(int i=0;i<nc;i++){idc[core[i]]=i;if(i+1==nc||mp(core[i+1])!=mp(core[i]))gr[++ng]=i+1;}
  {unordered_map<u,vector<u>> h;FILE*f=fopen(av[3],"r");if(!f){perror(av[3]);exit(2);}char l[256];while(fgets(l,256,f)){u a=0,b=0;char*p=l;int x,k;while(sscanf(p,"%d%n",&x,&k)==1){p+=k;if(idc[x]>=0)b|=1ULL<<idc[x];else a|=1ULL<<idf[x];}h[a].push_back(b);}fclose(f);for(auto&z:h)groups.push_back(z);}
  int base=v+1-(int)med.size()-big;
  bool imp;Res R0;R0.load(clauses(0,imp));R0.dolls();int G=R0.V[nc];
  fprintf(stderr,"N=%d v=%d core=%d medium=%zu large=%d fixed=%d V0=%d needed=%d-e t=%.1f\n",N,v,nc,med.size(),big,nf,G,base,(double)clock()/CLOCKS_PER_SEC-t0);
  if(G>=base){printf("third    LARGER SET: F4(%d) > %d\n",N,v);return 1;}
  vector<int> pats;map<int,vector<int>> VP;for(int m=3;m<(1<<(N/med[0]));m++)if(__builtin_popcount(m)>1){auto c=clauses(fixed({m}),imp);if(imp)continue;pats.push_back(m);}
  for(int m:pats){Res r;r.load(clauses(fixed({m}),imp));r.dolls();VP[m]=vector<int>(r.V,r.V+nc+1);}
  fprintf(stderr,"patterns=%zu nodes=%lld t=%.1f\n",pats.size(),nodes,(double)clock()/CLOCKS_PER_SEC-t0);
  // list of all multisets of patterns
  long long fam=0,res=0;int emax=0;bool larger=false;vector<int> S;map<int,int> byE,solvedE;
  auto rec=[&](auto&&self,size_t ini,int e)->void{
    for(size_t i=ini;i<pats.size();i++){S.push_back(pats[i]);if(S.size()<=med.size()){u F=fixed(S);bool im=F==~0ULL;if(!im)for(auto&g:groups)if(sub(g.first,F)&&find(g.second.begin(),g.second.end(),0ULL)!=g.second.end()){im=true;break;}
      if(!im){fam++;int e2=e+__builtin_popcount(pats[i])-1;emax=max(emax,e2);byE[e2]++;int k=base-e2;
        int bound=99;for(int m:S)bound=min(bound,VP[m][nc]);
        if(k<=0){larger=true;fprintf(stderr,"LARGER e=%d\n",e2);}
        else if(bound>=k){res++;solvedE[e2]++;bool ii;Res r;r.load(clauses(F,ii));for(int j=0;j<65;j++)r.V[j]=99;for(int j=0;j<=nc;j++)for(int m:S)r.V[j]=min(r.V[j],VP[m][j]);
          if(r.dfs(((1ULL<<nc)-1)&~r.forbidden,0,k)){larger=true;fprintf(stderr,"LARGER:");for(int j=0;j<nc;j++)if(r.sol>>j&1)fprintf(stderr," %d",core[j]);fprintf(stderr," | patterns");for(int m:S)fprintf(stderr," %d",m);fputs("\n",stderr);}}
        self(self,i,e2);}}
      S.pop_back();}};
  rec(rec,0,0);
  fprintf(stderr,"families=%lld solved=%lld emax=%d by_e:",fam,res,emax);for(auto&z:byE)fprintf(stderr," %d:%d/%d",z.first,z.second,solvedE[z.first]);
  fprintf(stderr,"\nN=%d v=%d nodes=%lld t=%.1f\n",N,v,nodes,(double)clock()/CLOCKS_PER_SEC-t0);
  printf(larger?"third    LARGER SET: F4(%d) > %d\n":"third    F4(%d) <= %d\n",N,v);return larger;}
