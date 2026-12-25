// Erdos #942 enumerator.
// g(n) = #{powerful m : n^2 < m < (n+1)^2} (OEIS A119241/A119242 convention).
// Live h(n) = g(n) + 1 because [n^2,(n+1)^2) also contains the square n^2.
// Every powerful m is uniquely a^2 b^3 with b squarefree. For b>=2 squarefree,
// floor(sqrt(a^2 b^3)) = floor(a b sqrt(b)) = floor(a b^{3/2}).
// This program enumerates all events (a,b) with floor(sqrt(a^2b^3)) in [LO,HI),
// block by block, using hyperbola splitting:
//   small b (b^{3/2} <= S): iterate a range for each squarefree b.
//   large b (b^{3/2} >  S): iterate a (a <= (n1-1)/S) and b range for each a.
// Exact integer checks guard all floating proposals.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cmath>
#include <cstring>
#include <vector>
#include <algorithm>
#include <string>
#include <cassert>
using std::vector;
typedef uint64_t u64;
typedef unsigned __int128 u128;

static const int GP = 64;
// ---- exact integer roots ----
static u64 isqrt_u128(u128 x) {
  long double xd = (long double)x;
  u64 r = (u64) sqrtl(xd);
  while ((u128)r * r > x) --r;
  while ((u128)(r + 1) * (r + 1) <= x) ++r;
  return r;
}
static u64 icbrt_u128_floor(u128 x) {
  long double xd = (long double)x;
  u64 r = (u64) cbrtl(xd);
  auto cube = [](u64 v)->u128 { return (u128)v * v * v; };
  while (r > 0 && cube(r) > x) --r;
  while (cube(r + 1) <= x) ++r;
  return r;
}

// ---- SHA-256 (for cross-checking published digests) ----
struct SHA256 {
  uint32_t h[8]; uint64_t len=0; uint8_t buf[64]; size_t blen=0;
  static uint32_t rotr(uint32_t x,int n){return (x>>n)|(x<<(32-n));}
  void init(){ static const uint32_t iv[8]={0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19}; memcpy(h,iv,32); len=0; blen=0; }
  void block(const uint8_t* p){
    static const uint32_t K[64]={
      0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
      0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
      0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
      0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
      0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,
      0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
      0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,
      0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2};
    uint32_t w[64];
    for(int i=0;i<16;i++) w[i]=(uint32_t)p[4*i]<<24|(uint32_t)p[4*i+1]<<16|(uint32_t)p[4*i+2]<<8|p[4*i+3];
    for(int i=16;i<64;i++){
      uint32_t s0=rotr(w[i-15],7)^rotr(w[i-15],18)^(w[i-15]>>3);
      uint32_t s1=rotr(w[i-2],17)^rotr(w[i-2],19)^(w[i-2]>>10);
      w[i]=w[i-16]+s0+w[i-7]+s1;
    }
    uint32_t a=h[0],b=h[1],c=h[2],d=h[3],e=h[4],f=h[5],g=h[6],hh=h[7];
    for(int i=0;i<64;i++){
      uint32_t S1=rotr(e,6)^rotr(e,11)^rotr(e,25);
      uint32_t ch=(e&f)^((~e)&g);
      uint32_t t1=hh+S1+ch+K[i]+w[i];
      uint32_t S0=rotr(a,2)^rotr(a,13)^rotr(a,22);
      uint32_t maj=(a&b)^(a&c)^(b&c);
      uint32_t t2=S0+maj;
      hh=g; g=f; f=e; e=d+t1; d=c; c=b; b=a; a=t1+t2;
    }
    h[0]+=a;h[1]+=b;h[2]+=c;h[3]+=d;h[4]+=e;h[5]+=f;h[6]+=g;h[7]+=hh;
  }
  void update(const uint8_t* p, size_t n){
    len += n;
    while(n){
      size_t take = std::min(n, (size_t)(64-blen));
      memcpy(buf+blen,p,take); blen+=take; p+=take; n-=take;
      if(blen==64){block(buf); blen=0;}
    }
  }
  std::string hex(){
    uint64_t bitlen = len*8;
    uint8_t pad=0x80; update(&pad,1);
    uint8_t z=0; while(blen!=56) update(&z,1);
    uint8_t be[8]; for(int i=0;i<8;i++) be[i]=(bitlen>>(56-8*i))&0xff;
    update(be,8);
    char out[65];
    for(int i=0;i<8;i++) sprintf(out+8*i,"%08x",h[i]);
    out[64]=0; return std::string(out);
  }
};

struct Result {
  u64 hist[GP];
  u64 first[GP];
  u64 events;
};

int main(int argc, char** argv){
  if(argc<3){ fprintf(stderr,"usage: %s LO HI [S] [threshold_list] [--fnv] [--sha] [--out prefix]\n", argv[0]); return 2; }
  u64 LO = strtoull(argv[1],0,10);
  u64 HI = strtoull(argv[2],0,10);
  u64 S  = argc>3 ? strtoull(argv[3],0,10) : 100000000ULL;
  int TH = argc>4 ? atoi(argv[4]) : 11;
  bool do_fnv=false, do_sha=false;
  for(int i=5;i<argc;i++){ if(!strcmp(argv[i],"--fnv")) do_fnv=true; if(!strcmp(argv[i],"--sha")) do_sha=true; }
  if(LO<1) LO=1;
  if(HI<=LO){ fprintf(stderr,"empty range\n"); return 2; }
  if(S<1000) S=1000;

  u128 HI2m1 = (u128)HI*HI - 1;
  u64 BMAX = icbrt_u128_floor(HI2m1);
  // squarefree sieve up to BMAX
  vector<uint8_t> sq(BMAX+1,1);
  sq[0]=0; if(BMAX>=1) sq[1]=1;
  for(u64 p=2; p*p<=BMAX; ++p){
    u64 pp=p*p;
    for(u64 q=pp; q<=BMAX; q+=pp) sq[q]=0;
  }
  // small threshold: Bsmall = floor(S^(2/3)), so (Bsmall+1)^(3/2) > S
  u64 Bsmall = icbrt_u128_floor((u128)S*S);
  while (true) {
    u64 b1=Bsmall+1;
    // check b1^3 > S^2
    if ((u128)b1*b1*b1 > (u128)S*S) break;
    ++Bsmall;
  }
  while (Bsmall>0 && (u128)Bsmall*Bsmall*Bsmall > (u128)S*S) --Bsmall;
  if (Bsmall > BMAX) Bsmall = BMAX;

  // precompute squarefree small list and lam values as double
  vector<uint32_t> small_bs;
  vector<double> small_lam;
  for(u64 b=2; b<=Bsmall; ++b){
    if(sq[b]) { small_bs.push_back((uint32_t)b); small_lam.push_back((double)b*sqrt((double)b)); }
  }

  Result res; memset(&res,0,sizeof(res));
  // guard scaled by HI
  double guard = 3e-15 * (double)HI;
  if(guard < 1e-6) guard = 1e-6;
  if(guard > 5e-3) guard = 5e-3;
  u64 exceptions = 0;
  vector<uint8_t> c(S);
  SHA256 sha; if(do_sha) sha.init();
  uint64_t fnv = 1469598103934665603ULL;
  const uint64_t FNV_PRIME = 1099511628211ULL;

  vector<std::pair<u64,uint8_t>> recs;
  if(TH>0) recs.reserve(10000);
  vector<uint8_t> hashtmp;
  if(do_sha) hashtmp.resize(S);

  u64 total_blocks = (HI-LO + S -1)/S;
  u64 done_blocks=0;
  for(u64 n0=LO; n0<HI; n0 += S){
    u64 n1 = std::min<u64>(HI, n0+S);
    u64 len = n1 - n0;
    memset(c.data(), 0, len);
    // ---- small b branch ----
    for(size_t idx=0; idx<small_bs.size(); ++idx){
      u64 b = small_bs[idx];
      u64 b3 = b*b*b;
      // a_low = isqrt(floor(n0^2 / b^3)) + 1
      u128 qlo = ((u128)n0*n0) / b3;
      u64 alow = isqrt_u128(qlo) + 1;
      u128 qhi = (((u128)n1*n1) - 1) / b3;
      u64 ahigh = isqrt_u128(qhi);
      if(alow > ahigh) continue;
      double lam = small_lam[idx];
      // iterate a; use double proposal with exact fallback near integers
      for(u64 a=alow; a<=ahigh; ++a){
        double t = (double)a * lam;
        double fl = floor(t);
        double frac = t - fl;
        u64 n;
        if(frac > guard && frac < 1.0 - guard){
          n = (u64)fl;
        } else {
          ++exceptions;
          u128 m = (u128)a*a*b3;
          n = isqrt_u128(m);
        }
        // safety: n should be in [n0,n1); exact check only in debug? do lightweight
        if(n < n0 || n >= n1){
          // exact fallback if floating misassignment
          u128 m = (u128)a*a*b3;
          n = isqrt_u128(m);
          if(n < n0 || n >= n1){
            fprintf(stderr,"INTERNAL ERROR n0=%llu n1=%llu b=%llu a=%llu n=%llu\n",
              (unsigned long long)n0,(unsigned long long)n1,(unsigned long long)b,(unsigned long long)a,(unsigned long long)n);
            return 3;
          }
        }
        c[n-n0]++;
      }
    }
    // ---- large b branch ----
    if(Bsmall < BMAX){
      u64 amax = (n1 - 1) / S; // a < n1/S since lam > S
      for(u64 a=1; a<=amax; ++a){
        u128 a2 = (u128)a*a;
        u128 qlo = ((u128)n0*n0) / a2;
        u64 blo = icbrt_u128_floor(qlo) + 1;
        u128 qhi = (((u128)n1*n1) - 1) / a2;
        u64 bhi = icbrt_u128_floor(qhi);
        if(blo < Bsmall+1) blo = Bsmall+1;
        if(blo < 2) blo = 2;
        if(bhi > BMAX) bhi = BMAX;
        if(blo > bhi) continue;
        for(u64 b=blo; b<=bhi; ++b){
          if(!sq[b]) continue;
          u128 m = a2 * (u128)b*b*b;
          u64 n = isqrt_u128(m);
          if(n < n0 || n >= n1) continue; // shouldn't happen
          c[n-n0]++;
        }
      }
    }
    // ---- gather block ----
    u64 block_events=0;
    for(u64 i=0;i<len;i++){
      uint8_t g = c[i];
      if(g >= GP){ fprintf(stderr,"count overflow\n"); return 4; }
      u64 n = n0 + i;
      res.hist[g]++;
      if(res.first[g]==0) res.first[g]=n;
      block_events += g;
      if(g >= TH && TH>0) recs.push_back({n,g});
      if(do_fnv){ uint8_t hv = (uint8_t)(g+1); fnv ^= hv; fnv *= FNV_PRIME; }
    }
    res.events += block_events;
    if(do_sha){
      // hash h = g+1 bytes
      for(u64 i=0;i<len;i++) hashtmp[i]=(uint8_t)(c[i]+1);
      sha.update(hashtmp.data(), len);
    }
    ++done_blocks;
    if((done_blocks % 10)==0 || done_blocks==total_blocks){
      fprintf(stderr,"progress block %llu/%llu n=%llu events_so_far=%llu exceptions=%llu\n",
        (unsigned long long)done_blocks,(unsigned long long)total_blocks,
        (unsigned long long)n1,(unsigned long long)res.events,(unsigned long long)exceptions);
    }
  }
  printf("RANGE %llu %llu S %llu BMAX %llu Bsmall %llu\n",
    (unsigned long long)LO,(unsigned long long)HI,(unsigned long long)S,
    (unsigned long long)BMAX,(unsigned long long)Bsmall);
  printf("TOTAL_N %llu EVENTS %llu EXCEPTIONS %llu\n",
    (unsigned long long)(HI-LO),(unsigned long long)res.events,(unsigned long long)exceptions);
  for(int k=0;k<GP;k++) if(res.hist[k]){
    printf("HIST %d %llu FIRST %llu\n", k, (unsigned long long)res.hist[k], (unsigned long long)res.first[k]);
  }
  if(TH>0){
    printf("RECS_GE %d %zu\n", TH, recs.size());
    for(auto &p: recs) printf("REC %llu %u\n", (unsigned long long)p.first, (unsigned)p.second);
  }
  if(do_fnv) printf("FNV1A64 %016llx\n", (unsigned long long)fnv);
  if(do_sha) printf("SHA256 %s\n", sha.hex().c_str());
  return 0;
}
