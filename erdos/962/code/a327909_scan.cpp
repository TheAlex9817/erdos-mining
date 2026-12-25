// Erdős #962 / OEIS A327909 extension scanner.
// Streams all NMAX-smooth integers x >= X0 with their largest prime factor gpf(x)
// using a segmented fixed-point logarithmic sieve, feeds them to the exact
// monotone step-function / union-find scan, and reports A(n) = minimal start of a
// run of >= n consecutive integers each having a prime factor > n.
//
// Single-threaded. Usage:
//   scan962 X0 NMAX time_limit_seconds X1max outfile [NLO] [progress_file]
// Default NLO=1. The initial barrier is X0-1, assumed n-smooth for all n>=NLO.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cmath>
#include <cstring>
#include <vector>
#include <algorithm>
#include <chrono>
#include <string>
typedef uint64_t u64; typedef uint16_t u16; typedef int32_t i32;
static const u64 MOD=32ULL*27*25*7*11*13;

struct Bk { int lo; u64 L; };

static int NMAX, NLO;
static std::vector<int> pr;
static std::vector<u16> lgp, pat;
static std::vector<u64> A;
static std::vector<int> nxt;

static inline int find_next(int i){
  int r=i; while(nxt[r]!=r) r=nxt[r];
  while(nxt[i]!=r){ int t=nxt[i]; nxt[i]=r; i=t; }
  return r;
}
static inline void assign_from(int lo, long long top, u64 val){
  if(top<lo) return;
  if(top>NMAX) top=NMAX;
  if(top<lo) return;
  for(int nn=find_next(lo); nn<=(int)top; nn=find_next(nn)){
    A[nn]=val;
    nxt[nn]=nn+1;
  }
}

int main(int argc,char**argv){
  if(argc<6){
    fprintf(stderr,"usage: %s X0 NMAX time_limit_seconds X1max outfile [NLO] [progress_file]\n",argv[0]);
    return 1;
  }
  u64 X0=strtoull(argv[1],0,10);
  NMAX=atoi(argv[2]);
  double tlimit=atof(argv[3]);
  u64 X1max=strtoull(argv[4],0,10);
  std::string outfile=argv[5];
  NLO=argc>6?atoi(argv[6]):1;
  std::string progfile=argc>7?argv[7]:"";

  if(NMAX<40 || NMAX>=4096 || NLO<1 || NLO>NMAX){
    fprintf(stderr,"bad NMAX/NLO\n"); return 1;
  }
  // primes up to NMAX
  std::vector<char> isp(NMAX+1,1); isp[0]=isp[1]=0;
  for(int i=2;i*i<=NMAX;i++) if(isp[i]) for(int j=i*i;j<=NMAX;j+=i) isp[j]=0;
  for(int i=2;i<=NMAX;i++) if(isp[i]){ pr.push_back(i); lgp.push_back((u16)lround(256.0*log2((double)i))); }
  pat.assign(MOD,0);
  for(size_t i=0;i<pr.size()&&pr[i]<=13;i++){
    int p=pr[i]; int e=(p==2?5:p==3?3:p==5?2:1); u64 q=1;
    for(int t=0;t<e;t++){ q*=p; for(u64 x=0;x<MOD;x+=q) pat[x]+=lgp[i]; }
  }
  A.assign(NMAX+2,0);
  nxt.resize(NMAX+3);
  for(int i=0;i<=NMAX+2;i++) nxt[i]=i;

  // stack of barriers: thresholds in [lo, next.lo-1] have last barrier L
  std::vector<Bk> st;
  st.push_back({NLO, X0-1});

  auto process_event = [&](u64 x, int g){
    int ge = g<NLO?NLO:g;
    int hiN=NMAX;
    while(!st.empty() && st.back().lo >= ge){
      Bk B=st.back(); st.pop_back();
      int lo2=B.lo;
      long long m=(long long)(x - B.L - 1);
      int top=(int)std::min<long long>(hiN, m);
      assign_from(lo2, top, B.L+1);
      hiN=lo2-1;
    }
    if(!st.empty() && hiN>=ge){
      Bk &B=st.back();
      long long m=(long long)(x - B.L - 1);
      int top=(int)std::min<long long>(hiN, m);
      assign_from(ge, top, B.L+1);
    }
    st.push_back({ge, x});
  };

  auto gpf_small_exact = [&](u64 x)->int{
    int g=1;
    for(int p:pr){
      if((u64)p*(u64)p>x) break;
      if(x%p==0){ g=p; while(x%p==0) x/=p; }
    }
    if(x>1) g=(int)std::max<u64>((u64)g,x);
    return g;
  };

  u64 S=1ULL<<17;
  std::vector<u16> lg(S), gp(S);
  auto t0=std::chrono::steady_clock::now();
  auto lastprog=t0;
  u64 Xcur=X0;
  u64 npts=0, nseg=0;
  bool stopped=false;
  u64 finishedAt=0;
  // Small exact mode (x < 2^24) uses trial division.
  const u64 SMALL=1ULL<<24;

  for(u64 lo=X0; lo<X1max; lo+=S){
    u64 n=std::min(S, X1max-lo);
    // time check
    if((nseg & 1023)==0){
      auto now=std::chrono::steady_clock::now();
      double el=std::chrono::duration<double>(now-t0).count();
      if(el>=tlimit){ Xcur=lo; stopped=true; break; }
      if(!progfile.empty() && std::chrono::duration<double>(now-lastprog).count()>=2.0){
        lastprog=now;
        int maxfound=0,cnt=0;
        for(int i=NLO;i<=NMAX;i++) if(A[i]){cnt++; if(i>maxfound) maxfound=i;}
        FILE* pf=fopen(progfile.c_str(),"w");
        if(pf){ fprintf(pf,"elapsed=%.1f Xcur=%lu smooth_events=%lu found=%d maxfound=%d lastA=%lu\n",el,lo,npts,cnt,maxfound, maxfound?A[maxfound]:0); fclose(pf); }
      }
    }
    nseg++;
    if(lo<SMALL){
      // exact per-integer trial division for small x
      for(u64 i=0;i<n;i++){
        u64 x=lo+i;
        int g=gpf_small_exact(x);
        if(g<=NMAX){ npts++; process_event(x,g); }
      }
      continue;
    }
    // pattern for small primes
    u64 off=lo%MOD, done=0;
    while(done<n){ u64 cc=std::min(n-done, MOD-off); memcpy(&lg[done],&pat[off],cc*2); done+=cc; off=0; }
    memset(gp.data(),0,n*2);
    for(size_t i=0;i<pr.size();i++){
      int p=pr[i]; u16 l=lgp[i];
      u64 q=p; int k=1;
      if(p<=13){ int e=(p==2?5:p==3?3:p==5?2:1); for(int t=0;t<e;t++) q*=p; k=e+1; }
      for(; q<lo+n; q*=p, k++){
        u64 s=(lo+q-1)/q*q;
        if(p>13 && k==1){
          for(u64 x=s-lo; x<n; x+=q){ lg[x]+=l; gp[x]=p; }
        } else {
          for(u64 x=s-lo; x<n; x+=q) lg[x]+=l;
        }
        if(q > (lo+n)/p) break;
      }
    }
    int thr=(int)floor(256.0*(log2((double)lo)-5.0));
    for(u64 i=0;i<n;i++){
      if((int)lg[i]>=thr){
        u64 x=lo+i;
        int g=gp[i];
        if(!g){
          g=1; u64 y=x;
          for(int p:{2,3,5,7,11,13}){
            if(y%p==0){ g=p; while(y%p==0) y/=p; }
          }
          if(y!=1){ fprintf(stderr,"BAD smooth at %lu y=%lu\n",x,y); exit(1); }
        }
        npts++;
        process_event(x,g);
      }
    }
    Xcur=lo+n;
  }
  if(!stopped && Xcur<X1max) Xcur=X1max;
  u64 scan_end=Xcur;

  // Finalize using virtual barrier at scan_end (all processed integers < scan_end).
  process_event(scan_end, 0);

  auto t1=std::chrono::steady_clock::now();
  double sec=std::chrono::duration<double>(t1-t0).count();
  FILE* of=fopen(outfile.c_str(),"w");
  if(!of){ perror("outfile"); return 1; }
  fprintf(of,"# X0=%lu NLO=%d NMAX=%d time_limit=%.1f X1max=%lu\n",X0,NLO,NMAX,tlimit,X1max);
  fprintf(of,"# scan_end=%lu elapsed_sec=%.3f smooth_events=%lu stopped_by_time=%d\n",scan_end,sec,npts,(int)stopped);
  fprintf(of,"# A(n) values (n start) and lower bounds for unfound\n");
  for(int n=NLO;n<=NMAX;n++){
    if(A[n]) fprintf(of,"%d %lu\n",n,A[n]);
  }
  // Also report unfound as > lower bound where meaningful
  fprintf(of,"# UNFOUND (A(n) > scan_end - n):\n");
  for(int n=NLO;n<=NMAX;n++){
    if(!A[n]){
      long long lb=(long long)scan_end - n;
      if(lb<0) lb=0;
      fprintf(of,"# %d >%lld\n",n,lb);
    }
  }
  fprintf(of,"# DONE scan_end=%lu elapsed_sec=%.3f events=%lu\n",scan_end,sec,npts);
  fclose(of);
  fprintf(stderr,"DONE X0=%lu scan_end=%lu NLO=%d NMAX=%d events=%lu sec=%.3f\n",X0,scan_end,NLO,NMAX,npts,sec);
  return 0;
}
