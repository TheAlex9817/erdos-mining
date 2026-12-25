// Exhaustive search for primitive signed reciprocal zero-sum sets.
// Adapted from the public bloques.cpp of jcorrochanoj/erdos-problems
// (erdos-319/src/bloques.cpp, the program behind the verified N<=107 frontier).
// Changes in this version:
//   1. primitive() uses an exact gcd-pruned subset-sum DP with unordered_map
//      instead of the memory-heavy meet-in-the-middle arrays, keeping RAM well
//      below 4 GB for ~57-71 terms.
//   2. If environment variable FORCE_N is set, the block containing denominator
//      FORCE_N keeps only options that use FORCE_N and that item cannot be
//      skipped; candidate solutions must also contain |term| = FORCE_N; a
//      branch is pruned when the force item has no compatible option remaining.
//      This is used when extending a verified frontier: a new primitive set
//      must contain the newly added active denominator.
// Busqueda exhaustiva exacta (solo enteros) de relaciones primitivas de tamano >= k.
// uso: bloques L0 k hilos segundos n1 n2 n3 ...    (n_i = denominadores activos)
// Salida: "FOUND w : n*signo ..." o "INFEASIBLE" (busqueda completa) o "TIMEOUT".
// Teoria: ver RESEARCH.md (Lema de bloques, dominancia, poda por subsumas).
#include <algorithm>
#include <atomic>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <mutex>
#include <numeric>
#include <string>
#include <thread>
#include <vector>
#include <unordered_map>
using namespace std;
typedef int64_t i64; typedef uint64_t u64;

struct Opt { int v, w; vector<int> V; vector<int> pat; }; // valor total, peso, subsumas no vacias enteras, terminos con signo
struct Item { vector<Opt> o; int maxw=0, maxabs=0; bool last=false; string name; };

static int L0,K; static vector<Item> items; static int NI, S, WORDS; static int lastItem=-1;
static int FORCE_N=0, FORCE_ITEM=-1;
static map<int,vector<int>> lastByV;
static atomic<bool> stopAll(false), timedOut(false);
static atomic<i64> nodes(0), cands(0);
static mutex mu; static vector<int> found;
static chrono::steady_clock::time_point t0; static double TL;

#define MAXW 1200
struct BS { u64 a[MAXW]; };
static inline bool tst(const BS&b,int x){ x+=S; if(x<0||x>2*S) return false; return b.a[x>>6]>>(x&63)&1; }
static void orshift(BS&d,const BS&s,int k){ // d |= s desplazado k
  int W=WORDS;
  if(k>=0){ int q=k>>6,r=k&63;
    if(!r) for(int i=q;i<W;i++) d.a[i]|=s.a[i-q];
    else { d.a[q]|=s.a[0]<<r; for(int i=q+1;i<W;i++) d.a[i]|=(s.a[i-q]<<r)|(s.a[i-q-1]>>(64-r)); }
  } else { k=-k; int q=k>>6,r=k&63;
    if(!r) for(int i=0;i+q<W;i++) d.a[i]|=s.a[i+q];
    else { for(int i=0;i+q+1<W;i++) d.a[i]|=(s.a[i+q]>>r)|(s.a[i+q+1]<<(64-r)); d.a[W-1-q]|=s.a[W-1]>>r; }
  }
}

// Comprobacion exhaustiva final: suma 0 y ningun subconjunto propio no vacio de suma 0.
// DP exacta con poda por mcd (segura y de bajo consumo de memoria).
static int largest_prime_factor(int n){
  int p=1,d=2;
  while(n>1){
    while(n%d==0){p=d;n/=d;}
    if((long long)d*d>n){ if(n>1) p=max(p,n); break; }
    d += (d==2?1:2);
  }
  return p;
}
static bool primitive(const vector<int>&t){
  i64 L=1; for(int x:t){ i64 n=llabs(x); L=L/__gcd(L,n)*n; }
  int k=t.size(); vector<i64> v(k); i64 tot=0;
  for(int i=0;i<k;i++){ v[i]=L/llabs(t[i]); tot+=(t[i]>0?v[i]:-v[i]); }
  if(tot) return false;
  vector<int> ord(k); for(int i=0;i<k;i++) ord[i]=i;
  sort(ord.begin(),ord.end(),[&](int a,int b){ int pa=largest_prime_factor(abs(t[a])), pb=largest_prime_factor(abs(t[b])); if(pa!=pb) return pa>pb; return abs(t[a])<abs(t[b]); });
  vector<i64> w(k); for(int i=0;i<k;i++){ int id=ord[i]; w[i]=(t[id]>0?v[id]:-v[id]); }
  unordered_map<i64,i64> dp, ndp; dp.reserve(4096); dp[0]=1;
  for(int idx=0;idx<k;idx++){
    i64 x=w[idx]; ndp=dp; ndp.reserve(dp.size()*2+16);
    for(auto &kv:dp){ ndp[kv.first+x]+=kv.second; }
    if(idx+1<k){
      i64 g=0; for(int j=idx+1;j<k;j++) g=__gcd(g,(i64)llabs(w[j]));
      if(g>1){ dp.clear(); dp.reserve(ndp.size()); for(auto &kv:ndp) if(kv.first%g==0) dp[kv.first]=kv.second; ndp.swap(dp); }
      else ndp.swap(dp);
    } else { dp.clear(); for(auto &kv:ndp) if(kv.first==0) dp[kv.first]=kv.second; }
  }
  auto it=dp.find(0); i64 c=(it==dp.end()?0:it->second);
  return c==2;
}

struct Th {
  vector<BS> st; vector<int> cur; i64 nd=0;
  vector<vector<int>> path; // no usado en modo normal
  Th():st(NI+2){}
  void candidate(){ cands++; if(FORCE_N){ bool ok=false; for(int x:cur) if(abs(x)==FORCE_N){ ok=true; break; } if(!ok) return; } if(!primitive(cur)) return; lock_guard<mutex> g(mu); if(cur.size()>found.size()) found=cur; stopAll=true; }
  static inline bool compat(const BS&b,const Opt&o){ for(int x:o.V) if(tst(b,-x)) return false; return true; }
  // Si target>=0 no se explora: se enumeran prefijos a profundidad dada.
  int prefDepth=-1; i64 want=-1, cnt=0;
  void rec(int d,u64 rem,int tot,int w,bool nz){
    if(stopAll) return;
    if((++nd&4095)==0){ nodes+=4096; if(chrono::duration<double>(chrono::steady_clock::now()-t0).count()>TL){ timedOut=true; stopAll=true; return; } }
    if(d==prefDepth){ if(cnt++!=want) return; }
    const BS&b=st[d];
    // opciones permitidas por item; cota de peso y de rango
    bool forcePending = (FORCE_N>0 && FORCE_ITEM>=0 && ((rem>>FORCE_ITEM)&1));
    int ub=w, range=0, best=-1, bestc=1<<30, bestw=0; u64 rem2=rem;
    static thread_local vector<vector<vector<int>>> buf; if(buf.empty()) buf.assign(NI+2,vector<vector<int>>(NI));
    auto&al=buf[d];
    for(u64 r=rem;r;r&=r-1){ int i=__builtin_ctzll(r); if(i==lastItem) continue;
      auto&A=al[i]; A.clear(); int mw=0,ma=0; auto&O=items[i].o;
      for(int q=0;q<(int)O.size();q++){ const Opt&o=O[q];
        if(!nz&&o.v<0) continue;                       // simetria global de signo
        if(o.v==-tot&&nz){ // posible cierre: relacion completa con lo ya elegido
          bool ok=w+o.w>=K; if(ok) for(int x:o.V) if(x!=-tot&&tst(b,-x)){ok=false;break;}
          if(ok){ size_t z=cur.size(); cur.insert(cur.end(),o.pat.begin(),o.pat.end()); candidate(); cur.resize(z); if(stopAll) return; }
          continue; }
        if(!compat(b,o)) continue;
        A.push_back(q); mw=max(mw,o.w); ma=max(ma,abs(o.v)); }
      if(A.empty()){ rem2&=~(1ULL<<i); continue; }
      ub+=mw; range+=ma;
      int c=A.size(); if(c<bestc||(c==bestc&&ma>bestw)){bestc=c;best=i;bestw=ma;}
    }
    if(forcePending && ((rem2>>FORCE_ITEM)&1)==0) return;
    if(lastItem>=0&&(rem>>lastItem&1)){
      int need=K-ub, mw=-1; // peso minimo que debe aportar el ultimo bloque
      if(items[lastItem].maxw<need) return;
      if(best<0){ // solo queda el ultimo bloque: debe cerrar exactamente
        auto it=lastByV.find(-tot); if(it==lastByV.end()) return;
        for(int q:it->second){ const Opt&o=items[lastItem].o[q]; if(w+o.w<K) continue;
          bool ok=true; for(int x:o.V) if(x!=-tot&&tst(b,-x)){ok=false;break;}
          if(!ok) continue;
          size_t z=cur.size(); cur.insert(cur.end(),o.pat.begin(),o.pat.end()); candidate(); cur.resize(z); if(stopAll) return; }
        return; }
      int ma=0; bool any=false;
      for(const Opt&o:items[lastItem].o){ // ordenadas por peso decreciente
        if(o.w<need) break;
        if(o.v==-tot){ any=true; ma=max(ma,abs(o.v)); continue; } // compatible solo como cierre inmediato; se trata de forma conservadora
        bool ok=compat(b,o);
        if(ok){ any=true; mw=max(mw,o.w); ma=max(ma,abs(o.v)); } }
      if(!any&&need>0) return;
      range+=max(ma,items[lastItem].maxabs);
      // cierre inmediato con el ultimo bloque (todos los demas a 0)
      auto it=lastByV.find(-tot);
      if(nz&&it!=lastByV.end()) for(int q:it->second){ const Opt&o=items[lastItem].o[q]; if(w+o.w<K) continue;
          bool ok=true; for(int x:o.V) if(x!=-tot&&tst(b,-x)){ok=false;break;}
          if(!ok) continue;
          size_t z=cur.size(); cur.insert(cur.end(),o.pat.begin(),o.pat.end()); candidate(); cur.resize(z); if(stopAll) return; }
    } else { if(ub<K) return; if(best<0) return; }
    if(abs(tot)>range) return;
    u64 rn=rem2&~(1ULL<<best); auto A=al[best];
    stable_sort(A.begin(),A.end(),[&](int x,int y){return items[best].o[x].w>items[best].o[y].w;});
    int mw=items[best].o[A[0]].w, slack=1<<30;
    if(!(lastItem>=0&&(rem>>lastItem&1))) slack=ub-K; else slack=ub+items[lastItem].maxw-K;
    for(int q:A){ const Opt&o=items[best].o[q]; if(mw-o.w>slack) break;
      BS&c=st[d+1]; memcpy(c.a,b.a,WORDS*8); for(int x:o.V) orshift(c,b,x);
      size_t z=cur.size(); cur.insert(cur.end(),o.pat.begin(),o.pat.end());
      rec(d+1,rn,tot+o.v,w+o.w,true); cur.resize(z); if(stopAll) return; }
    if(mw<=slack && best!=FORCE_ITEM){ memcpy(st[d+1].a,b.a,WORDS*8); rec(d+1,rn,tot,w,nz); }
  }
};

int main(int c,char**a){
  L0=atoi(a[1]); K=atoi(a[2]); int T=atoi(a[3]); TL=atof(a[4]); vector<int> U; for(int i=5;i<c;i++) U.push_back(atoi(a[i]));
  if(const char* fn=getenv("FORCE_N")) FORCE_N=atoi(fn);
  t0=chrono::steady_clock::now();
  // --- construir items ---
  vector<vector<int>> bl; vector<i64> be; vector<int> sing;
  for(int n:U){ i64 e=n/__gcd(n,L0); if(e==1){ sing.push_back(n); continue; }
    vector<int> B{n}; for(size_t i=0;i<bl.size();) if(__gcd(be[i],e)>1){ B.insert(B.end(),bl[i].begin(),bl[i].end()); e=e/__gcd(e,be[i])*be[i]; bl.erase(bl.begin()+i); be.erase(be.begin()+i);} else i++;
    sort(B.begin(),B.end()); bl.push_back(B); be.push_back(e); }
  for(size_t i=0;i<be.size();i++) for(size_t j=0;j<i;j++) if(__gcd(be[i],be[j])!=1) abort();
  for(int n:sing){ Item I; I.name=to_string(n); for(int s:{1,-1}){ Opt o; o.v=s*(L0/n); o.w=1; o.V={o.v}; o.pat={s*n}; I.o.push_back(o);} if(FORCE_N==n) FORCE_ITEM=(int)items.size(); items.push_back(I); }
  for(size_t i=0;i<bl.size();i++){ auto&B=bl[i]; i64 M=be[i]*L0; for(int n:B) if(M%n) abort();
    if((int)B.size()>=K){ puts("ERROR k<=tamano de bloque"); return 3; } // las relaciones internas a un bloque se descartan
    Item I; I.name="B"+to_string(be[i]); int m=B.size(); i64 P=1; for(int j=0;j<m;j++)P*=3; vector<Opt> os;
    #pragma omp parallel for num_threads(T) schedule(dynamic,4096)
    for(i64 z=1;z<P;z++){ i64 y=z,s=0; int cnt=0; i64 val[40]; int pt[40];
      for(int j=0;j<m;j++,y/=3){ int r=y%3; if(!r)continue; int g=r==1?1:-1; val[cnt]=g*(M/B[j]); pt[cnt++]=g*B[j]; s+=val[cnt-1]; }
      if(s%be[i]) continue;
      Opt o; o.w=cnt; o.v=s/be[i]; o.pat.assign(pt,pt+cnt); vector<i64> ss(1ULL<<cnt); bool bad=false; ss[0]=0;
      for(u64 q=1;q<(1ULL<<cnt);q++){ int l=__builtin_ctzll(q); ss[q]=ss[q&(q-1)]+val[l]; if(ss[q]%be[i]==0){ if(ss[q]==0){bad=true;break;} o.V.push_back(ss[q]/be[i]); } }
      if(bad) continue; // contiene ya una relacion (solo valdria si A cabe en un bloque)
      sort(o.V.begin(),o.V.end()); o.V.erase(unique(o.V.begin(),o.V.end()),o.V.end());
      #pragma omp critical
      os.push_back(o); }
    bool forceBlock=(FORCE_N>0 && find(B.begin(),B.end(),FORCE_N)!=B.end());
    if(forceBlock){ vector<Opt> fo; for(auto&o:os){ for(int x:o.pat) if(abs(x)==FORCE_N){ fo.push_back(o); break; } } os.swap(fo); if(os.empty()){ puts("ERROR fuerza sin opciones"); return 3; } }
    sort(os.begin(),os.end(),[](const Opt&x,const Opt&y){ if(x.v!=y.v)return x.v<y.v; if(x.V.size()!=y.V.size())return x.V.size()<y.V.size(); if(x.w!=y.w) return x.w>y.w; if(x.V!=y.V) return x.V<y.V; return x.pat<y.pat; });
    // dominancia: mismo v, V_A subconjunto de V_B, w_A>=w_B  => sobra B
    size_t raw=os.size(); vector<Opt> kp; size_t g0=0;
    for(auto&o:os){ if(kp.size()>g0&&kp[g0].v!=o.v) g0=kp.size(); bool dom=false;
      for(size_t q=g0;q<kp.size()&&!dom;q++) if(kp[q].w>=o.w&&includes(o.V.begin(),o.V.end(),kp[q].V.begin(),kp[q].V.end())) dom=true;
      if(!dom) kp.push_back(o); }
    stable_sort(kp.begin(),kp.end(),[](const Opt&x,const Opt&y){return x.w>y.w;});
    I.o=kp; printf("bloque e=%ld {",(long)be[i]); for(int n:B)printf("%d ",n); printf("} opciones %zu -> %zu\n",raw,kp.size());
    if(forceBlock && !kp.empty()) FORCE_ITEM=(int)items.size();
    if(!kp.empty()) items.push_back(I); }
  NI=items.size(); S=0; int big=-1;
  for(int i=0;i<NI;i++){ for(auto&o:items[i].o){ items[i].maxw=max(items[i].maxw,o.w); int ex=abs(o.v); for(int x:o.V) ex=max(ex,abs(x)); items[i].maxabs=max(items[i].maxabs,ex);} S+=items[i].maxabs; if(items[i].o.size()>300&&(big<0||items[i].o.size()>items[big].o.size())) big=i; }
  lastItem=big; if(big>=0) for(int q=0;q<(int)items[big].o.size();q++) lastByV[items[big].o[q].v].push_back(q);
  WORDS=(2*S)/64+1; if(WORDS>MAXW||NI>63){ puts("ERROR tamano"); return 2; }
  int tw=0; for(auto&I:items)tw+=I.maxw; printf("L0=%d k=%d items=%d peso max=%d S=%d words=%d ultimo=%s\n",L0,K,NI,tw,S,WORDS,big>=0?items[big].name.c_str():"-");
  if(FORCE_N>0){ printf("FORCE +%d item=%d\n",FORCE_N,FORCE_ITEM); if(FORCE_ITEM<0){ puts("ERROR no force item"); return 3; } } fflush(stdout);
  // --- paralelizar por prefijos ---
  int PD= NI>9?8:0; u64 all=(1ULL<<NI)-1; i64 np=0;
  auto init=[&](Th&t){ memset(t.st[0].a,0,WORDS*8); t.st[0].a[S>>6]|=1ULL<<(S&63); };
  if(PD){ Th t; init(t); t.prefDepth=PD; t.want=-2; t.rec(0,all,0,0,false); np=t.cnt; } else np=1;
  printf("prefijos %ld (prof %d) %.1fs\n",(long)np,PD,chrono::duration<double>(chrono::steady_clock::now()-t0).count()); fflush(stdout);
  atomic<i64> nx(0),done(0);
  if(!stopAll){ vector<thread> th; for(int i=0;i<T;i++) th.emplace_back([&]{ Th t; init(t); t.prefDepth=PD?PD:-1; i64 j; while((j=nx++)<np&&!stopAll){ t.want=j; t.cnt=0; t.rec(0,all,0,0,false); if(!stopAll){ i64 d=++done; if(d*10/np!=(d-1)*10/np){ printf("  %ld%% %.1fs\n",(long)(d*100/np),chrono::duration<double>(chrono::steady_clock::now()-t0).count()); fflush(stdout);} } } nodes+=t.nd&4095; }); for(auto&x:th)x.join(); }
  double el=chrono::duration<double>(chrono::steady_clock::now()-t0).count();
  if(!found.empty()){ sort(found.begin(),found.end(),[](int x,int y){return abs(x)<abs(y);}); printf("FOUND %zu :",found.size()); for(int x:found)printf(" %d",x); puts(""); }
  else if(timedOut) puts("TIMEOUT"); else if(done==np) puts("INFEASIBLE"); else puts("ERROR incompleto");
  printf("nodos=%ld candidatos=%ld prefijos=%ld/%ld t=%.1fs\n",(long)nodes.load(),(long)cands.load(),(long)done.load(),(long)np,el);
}
