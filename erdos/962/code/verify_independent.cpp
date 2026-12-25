// Independent verifier for Erdős #962 / OEIS A327909 lower bounds.
// Verifies that in [L,R) there is NO run of >= K consecutive integers each having
// a prime factor > K.
// Smoothness test is independent of the main scanner: single-precision logs with
// a small-prime wheel period (2^5 3^3 5 7 = 30240), all primes <= K, no gpf array,
// and a direct previous-barrier scan (no stack/union-find).
// Initial barrier is L-1 (caller verifies it is K-smooth).
// Exit 0 with OK if no qualifying run starts in [L,R); exit 2 if one is found.
// Usage: gapverify L R K [progress_file]
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cmath>
#include <cstring>
#include <vector>
#include <algorithm>
#include <chrono>
#include <string>
typedef uint64_t u64;
static const u64 PMOD=32ULL*27*5*7; // 30240
int main(int argc,char**argv){
  if(argc<4){ fprintf(stderr,"usage: %s L R K [progress]\n",argv[0]); return 1; }
  u64 L=strtoull(argv[1],0,10);
  u64 R=strtoull(argv[2],0,10);
  int K=atoi(argv[3]);
  std::string prog=argc>4?argv[4]:"";
  if(R<=L){ fprintf(stderr,"empty range\n"); return 1; }
  std::vector<char> isp(K+1,1); if(K>=0){isp[0]=0; if(K>=1)isp[1]=0;}
  for(int i=2;i*i<=K;i++) if(isp[i]) for(int j=i*i;j<=K;j+=i) isp[j]=0;
  std::vector<int> pr; std::vector<float> lp;
  for(int i=2;i<=K;i++) if(isp[i]){ pr.push_back(i); lp.push_back((float)log2((double)i)); }
  // pattern for powers of 2 (1..5), 3 (1..3), 5 (1), 7 (1)
  std::vector<float> pat(PMOD,0.0f);
  auto pat_add=[&](int p,int e){
    double l=log2((double)p); u64 q=1;
    for(int t=0;t<e;t++){ q*=(u64)p; for(u64 x=0;x<PMOD;x+=q) pat[x]+=(float)l; }
  };
  pat_add(2,5); pat_add(3,3); pat_add(5,1); pat_add(7,1);
  const u64 S=1ULL<<16; // 65536 floats = 256 KB
  std::vector<float> lg(S);
  auto t0=std::chrono::steady_clock::now();
  u64 last=L-1;
  u64 barriers=0;
  u64 maxgap=0;
  u64 nseg=0;
  bool fail=false; u64 failstart=0;
  u64 done_upto=L;
  for(u64 lo=L; lo<R; lo+=S){
    u64 n=std::min(S,R-lo);
    // copy periodic pattern
    u64 off=lo%PMOD, done=0;
    while(done<n){
      u64 cc=std::min(n-done, PMOD-off);
      memcpy(&lg[done], &pat[off], cc*sizeof(float));
      done+=cc; off=0;
    }
    u64 hi=lo+n;
    for(size_t i=0;i<pr.size();i++){
      int p=pr[i]; float l=lp[i];
      int e=0;
      if(p==2)e=5; else if(p==3)e=3; else if(p==5)e=1; else if(p==7)e=1;
      u64 q=(u64)p;
      for(int t=0;t<e;t++) q*=(u64)p; // start at p^(e+1) if e>0, else p
      while(q<hi){
        u64 s=(lo+q-1)/q*q;
        for(u64 x=s; x<hi; x+=q) lg[x-lo]+=l;
        if(q > hi/(u64)p) break;
        q*=(u64)p;
      }
    }
    double thr=log2((double)lo)-5.0;
    for(u64 i=0;i<n;i++){
      if((double)lg[i]>=thr){
        u64 x=lo+i;
        u64 gap=x-last-1;
        if(gap>maxgap) maxgap=gap;
        if(gap>=(u64)K){ fail=true; failstart=last+1; break; }
        last=x; barriers++;
      }
    }
    if(fail) break;
    done_upto=lo+n;
    nseg++;
    if(!prog.empty() && (nseg & 1023)==0){
      auto now=std::chrono::steady_clock::now();
      double el=std::chrono::duration<double>(now-t0).count();
      FILE* pf=fopen(prog.c_str(),"w");
      if(pf){ fprintf(pf,"L=%lu R=%lu K=%d done_upto=%lu barriers=%lu maxgap=%lu elapsed=%.1f\n",L,R,K,done_upto,barriers,maxgap,el); fclose(pf); }
    }
  }
  if(!fail){
    u64 tail=R-1-last;
    if(tail>maxgap) maxgap=tail;
    if(tail>=(u64)K){ fail=true; failstart=last+1; }
  }
  auto t1=std::chrono::steady_clock::now();
  double sec=std::chrono::duration<double>(t1-t0).count();
  if(!fail){
    printf("OK L=%lu R=%lu K=%d barriers=%lu maxgap=%lu last=%lu elapsed_sec=%.3f\n",L,R,K,barriers,maxgap,last,sec);
    return 0;
  } else {
    printf("FAIL L=%lu R=%lu K=%d found_start=%lu last=%lu maxgap=%lu elapsed_sec=%.3f\n",L,R,K,failstart,last,maxgap,sec);
    return 2;
  }
}
