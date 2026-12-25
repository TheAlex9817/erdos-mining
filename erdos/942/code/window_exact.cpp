// Independent integer-only checker for Erdos #942.
//
// Mode --range LO HI [S]:
//   Exact g(n) for n in [LO,HI), using only integer arithmetic for every event
//   assignment (n = isqrt(a^2 b^3)). Same hyperbola split as h942.cpp, but no
//   floating-point proposal for n and no shared code.
//
// Mode --single n:
//   Lists every powerful m strictly between n^2 and (n+1)^2 by scanning all
//   squarefree b <= cube_root((n+1)^2 - 1), with exact integer interval tests.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cmath>
#include <cstring>
#include <vector>
#include <algorithm>
#include <utility>
#include <string>
using std::vector;
typedef uint64_t u64;
typedef unsigned __int128 u128;

static u64 isqrt_u128(u128 x){
  u64 r=(u64)sqrtl((long double)x);
  while((u128)r*r>x) --r;
  while((u128)(r+1)*(r+1)<=x) ++r;
  return r;
}
static u64 icbrt_u128(u128 x){
  u64 r=(u64)cbrtl((long double)x);
  auto cube=[](u64 v)->u128{return (u128)v*v*v;};
  while(r>0 && cube(r)>x) --r;
  while(cube(r+1)<=x) ++r;
  return r;
}
static u64 cuberoot_floor_u128(u128 x){ return icbrt_u128(x); }
static std::string u128str(u128 x){
  if(x==0) return "0";
  std::string s;
  while(x){ s.push_back(char('0'+(int)(x%10))); x/=10; }
  std::reverse(s.begin(),s.end());
  return s;
}

static int do_single(u64 n){
  u128 n2=(u128)n*n;
  u128 np1_2=(u128)(n+1)*(n+1);
  u64 bmax=cuberoot_floor_u128(np1_2-1);
  vector<uint8_t> sq(bmax+1,1);
  sq[0]=0;
  for(u64 p=2;p*p<=bmax;++p) for(u64 q=p*p;q<=bmax;q+=p*p) sq[q]=0;
  struct Hit { u128 m; u64 a, b; };
  std::vector<Hit> hits;
  for(u64 b=2;b<=bmax;++b){
    if(!sq[b]) continue;
    double lam=(double)b*sqrt((double)b);
    u64 a0=(u64)((double)n/lam);
    u64 alo=(a0>=2?a0-1:1);
    u64 ahi=a0+2;
    u128 b3=(u128)b*b*b;
    for(u64 a=alo;a<=ahi;++a){
      u128 m=(u128)a*a*b3;
      if(n2<m && m<np1_2) hits.push_back({m,a,b});
    }
  }
  std::sort(hits.begin(),hits.end(),[](const Hit&x,const Hit&y){return x.m<y.m;});
  printf("SINGLE %llu COUNT %zu\n",(unsigned long long)n,hits.size());
  for(auto &h:hits) printf("HIT %s %llu %llu\n",u128str(h.m).c_str(),(unsigned long long)h.a,(unsigned long long)h.b);
  return 0;
}

int main(int argc,char**argv){
  if(argc>=2 && !strcmp(argv[1],"--single")){
    if(argc<3){fprintf(stderr,"usage: %s --single n\n",argv[0]);return 2;}
    return do_single(strtoull(argv[2],0,10));
  }
  if(argc>=4 && !strcmp(argv[1],"--range")){
    u64 LO=strtoull(argv[2],0,10), HI=strtoull(argv[3],0,10);
    u64 S=argc>4?strtoull(argv[4],0,10):10000000ULL;
    if(LO<1) LO=1;
    u128 HI2m1=(u128)HI*HI-1;
    u64 BMAX=cuberoot_floor_u128(HI2m1);
    vector<uint8_t> sq(BMAX+1,1); sq[0]=0;
    for(u64 p=2;p*p<=BMAX;++p) for(u64 q=p*p;q<=BMAX;q+=p*p) sq[q]=0;
    u64 Bsmall=cuberoot_floor_u128((u128)S*S);
    while((u128)(Bsmall+1)*(Bsmall+1)*(Bsmall+1)<=(u128)S*S) ++Bsmall;
    while(Bsmall>0 && (u128)Bsmall*Bsmall*Bsmall>(u128)S*S) --Bsmall;
    if(Bsmall>BMAX) Bsmall=BMAX;
    vector<uint32_t> small_bs;
    for(u64 b=2;b<=Bsmall;++b) if(sq[b]) small_bs.push_back((uint32_t)b);
    u64 hist[32]={0}, first[32]={0};
    u64 events=0;
    vector<uint8_t> c(S);
    int TH=10;
    vector<std::pair<u64,uint8_t>> recs;
    for(u64 n0=LO;n0<HI;n0+=S){
      u64 n1=std::min<u64>(HI,n0+S), len=n1-n0;
      memset(c.data(),0,len);
      for(uint32_t bb:small_bs){
        u64 b=bb; u128 b3=(u128)b*b*b;
        u64 alow=isqrt_u128(((u128)n0*n0)/b3)+1;
        u64 ahigh=isqrt_u128((((u128)n1*n1)-1)/b3);
        if(alow>ahigh) continue;
        for(u64 a=alow;a<=ahigh;++a){
          u128 m=(u128)a*a*b3;
          u64 n=isqrt_u128(m);
          if(n<n0||n>=n1){fprintf(stderr,"EXACT BOUNDS FAIL\n");return 3;}
          c[n-n0]++;
        }
      }
      if(Bsmall<BMAX){
        u64 amax=(n1-1)/S;
        for(u64 a=1;a<=amax;++a){
          u128 a2=(u128)a*a;
          u64 blo=cuberoot_floor_u128(((u128)n0*n0)/a2)+1;
          u64 bhi=cuberoot_floor_u128((((u128)n1*n1)-1)/a2);
          if(blo<Bsmall+1) blo=Bsmall+1;
          if(blo<2) blo=2;
          if(bhi>BMAX) bhi=BMAX;
          if(blo>bhi) continue;
          for(u64 b=blo;b<=bhi;++b){
            if(!sq[b]) continue;
            u128 m=a2*(u128)b*b*b;
            u64 n=isqrt_u128(m);
            if(n<n0||n>=n1) continue;
            c[n-n0]++;
          }
        }
      }
      for(u64 i=0;i<len;++i){
        uint8_t g=c[i]; u64 n=n0+i;
        hist[g]++; if(!first[g]) first[g]=n; events+=g;
        if(g>=TH) recs.push_back({n,g});
      }
    }
    printf("EXACT_RANGE %llu %llu S %llu BMAX %llu Bsmall %llu\n",
      (unsigned long long)LO,(unsigned long long)HI,(unsigned long long)S,
      (unsigned long long)BMAX,(unsigned long long)Bsmall);
    printf("EXACT_TOTAL_N %llu EVENTS %llu\n",
      (unsigned long long)(HI-LO),(unsigned long long)events);
    for(int k=0;k<32;k++) if(hist[k])
      printf("EXACT_HIST %d %llu FIRST %llu\n",k,
        (unsigned long long)hist[k],(unsigned long long)first[k]);
    printf("EXACT_RECS_GE %d %zu\n",TH,recs.size());
    for(auto&p:recs) printf("EXACT_REC %llu %u\n",(unsigned long long)p.first,(unsigned)p.second);
    return 0;
  }
  fprintf(stderr,"usage:\n  %s --single n\n  %s --range LO HI [S]\n",argv[0],argv[0]);
  return 2;
}
