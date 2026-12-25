#include <bits/stdc++.h>
using namespace std; typedef uint32_t u32; typedef uint64_t u64;
int N,m; vector<int> C; 
// hash sets with undo
struct HSet{
  static const int H=1<<18; vector<u32> tab; vector<int> used;
  int h(u32 p) const { return (p*2654435761u)>>14; }
  void clear(){ for(int i:used) tab[i]=0; used.clear(); }
  bool insert(u32 p){ int i=h(p); while(tab[i]){ if(tab[i]==p) return false; i=(i+1)&(H-1);} tab[i]=p; used.push_back(i); return true;}
  bool has(u32 p) const { int i=h(p); while(tab[i]){ if(tab[i]==p) return true; i=(i+1)&(H-1);} return false;}
  void removeLast(int n){ while((int)used.size()>n){ tab[used.back()]=0; used.pop_back(); } }
};
HSet sp,st,sq; // pair, triple, quad products
vector<int> act; int best; u64 bestmask, curmask; long long nodes;
bool collides(int x){
  int s=act.size();
  for(int i=0;i<s;i++) if(sp.has((u32)x*act[i])) return true;
  for(int i=0;i<s;i++){ u32 xi=(u32)x*act[i]; for(int j=i+1;j<s;j++) if(st.has(xi*act[j])) return true; }
  for(int i=0;i<s;i++){ u32 xi=(u32)x*act[i]; for(int j=i+1;j<s;j++){ u32 xij=xi*act[j]; for(int k=j+1;k<s;k++) if(sq.has(xij*act[k])) return true; } }
  return false;
}
void addprods(int x){
  int s=act.size();
  for(int i=0;i<s;i++){ sp.insert((u32)x*act[i]); }
  for(int i=0;i<s;i++){ u32 xi=(u32)x*act[i]; for(int j=i+1;j<s;j++) st.insert(xi*act[j]); }
  for(int i=0;i<s;i++){ u32 xi=(u32)x*act[i]; for(int j=i+1;j<s;j++){ u32 xij=xi*act[j]; for(int k=j+1;k<s;k++) sq.insert(xij*act[k]); } }
}
void dfs(u64 avail,int cur){
  nodes++;
  if(cur + __builtin_popcountll(avail) <= best) return;
  if(cur>best){ best=cur; bestmask=curmask; }
  if(!avail) return;
  int x=__builtin_ctzll(avail);
  u64 avail2=avail & ~(1ULL<<x);
  // include x
  if(!collides(C[x])){
    int np=sp.used.size(), nt=st.used.size(), nq=sq.used.size();
    addprods(C[x]); act.push_back(C[x]); curmask |= 1ULL<<x;
    dfs(avail2, cur+1);
    curmask &= ~(1ULL<<x); act.pop_back();
    sp.removeLast(np); st.removeLast(nt); sq.removeLast(nq);
  }
  dfs(avail2, cur);
}
int main(int argc,char**argv){
  N=atoi(argv[1]);
  auto smooth=[](int x){for(int p:{2,3,5,7})while(x%p==0)x/=p;return x==1;};
  for(int x=1;x<=N;x++) if(smooth(x)) C.push_back(x);
  m=C.size(); sp.tab.assign(HSet::H,0); st.tab.assign(HSet::H,0); sq.tab.assign(HSet::H,0);
  // order elements maybe by descending? currently C order ascending; try as given
  best=atoi(argc>2?argv[2]:0); bestmask=0; curmask=0; nodes=0;
  // optional seed witness values from argv[3..]
  if(argc>3){ for(int i=3;i<argc;i++){int v=atoi(argv[i]); for(int j=0;j<m;j++) if(C[j]==v) bestmask|=1ULL<<j;} }
  double t0=(double)clock()/CLOCKS_PER_SEC;
  dfs((1ULL<<m)-1, 0);
  printf("N=%d core=%d max=%d nodes=%lld t=%.2f A=",N,m,best,nodes,(double)clock()/CLOCKS_PER_SEC-t0);
  for(int i=0;i<m;i++) if(bestmask>>i&1) printf("%d ",C[i]); puts("");
}
