#include <bits/stdc++.h>
using namespace std;

int main(int argc, char** argv){
  unsigned long long N = 10000000000ULL;
  if (argc>1) N = strtoull(argv[1], nullptr, 10);
  unsigned long long SEG = 1ULL<<24;
  if (argc>2) SEG = strtoull(argv[2], nullptr, 10);

  unsigned long long fact[15];
  fact[0]=1; for(int k=1;k<=14;k++) fact[k]=fact[k-1]*k;

  size_t sn = (size_t)sqrt((long double)N)+2;
  vector<char> small(sn+1,1);
  if(sn>=0) small[0]=0;
  if(sn>=1) small[1]=0;
  for(size_t i=2;i*i<=sn;i++) if(small[i]) for(size_t j=i*i;j<=sn;j+=i) small[j]=0;
  vector<unsigned long long> base;
  for(size_t i=2;i<=sn;i++) if(small[i]) base.push_back(i);

  size_t bytes = (N/8)+2;
  vector<unsigned char> isPrime(bytes, 0xFF);
  auto setBit=[&](unsigned long long x,bool v){ if(v) isPrime[x>>3] |= (unsigned char)(1<<(x&7)); else isPrime[x>>3] &= (unsigned char)~(1<<(x&7)); };
  setBit(0,false);
  if(N>=1) setBit(1,false);

  for(unsigned long long low=2; low<=N; low += SEG){
    unsigned long long high = min(N, low+SEG-1);
    vector<unsigned char> seg((high-low)/8 + 2, 0xFF);
    auto segClear=[&](unsigned long long x){ unsigned long long idx=x-low; seg[idx>>3] &= (unsigned char)~(1<<(idx&7)); };
    for(auto p: base){
      unsigned long long start = max((unsigned long long)p*p, ((low + p -1)/p)*p);
      if(start > high) continue;
      for(unsigned long long j=start; j<=high; j+=p) segClear(j);
    }
    for(unsigned long long x=low; x<=high; x++){
      unsigned long long idx=x-low;
      bool v = (seg[idx>>3]>>(idx&7))&1;
      if(!v) setBit(x,false);
    }
  }

  FILE* listf = nullptr;
  if (argc>3) listf = fopen(argv[3], "w");
  unsigned long long count=0;
  unsigned long long sum=0;
  unsigned long long xors=0;

  vector<unsigned long long> ckpts;
  for(int j=1;j<=10;j++){ unsigned long long v=1; for(int i=0;i<j;i++) v*=10; if(v<=N) ckpts.push_back(v); }
  ckpts.push_back(2000000000ULL);
  ckpts.push_back(5000000000ULL);
  sort(ckpts.begin(),ckpts.end());
  ckpts.erase(unique(ckpts.begin(),ckpts.end()),ckpts.end());
  vector<unsigned long long> c2;
  for(auto v: ckpts) if(v<=N) c2.push_back(v);
  ckpts=c2;

  size_t ci=0;
  for(unsigned long long n=2;n<=N;n++){
    bool isp = (((isPrime[n>>3]>>(n&7))&1))!=0;
    if(isp){
      bool ok=true;
      for(int k=1;k<=14;k++){
        unsigned long long f=fact[k];
        if(f>=n) break;
        unsigned long long m=n-f;
        if(m>=2 && (((isPrime[m>>3]>>(m&7))&1))){ ok=false; break; }
      }
      if(ok){
        count++;
        sum += n;
        xors ^= n;
        if(listf){ fprintf(listf, "%llu\n", n); }
      }
    }
    if(ci<ckpts.size() && n==ckpts[ci]){
      fprintf(stderr, "CKPT %llu %llu\n", n, count);
      fflush(stderr);
      ci++;
    }
  }
  if(listf) fclose(listf);
  printf("N=%llu count=%llu sum=%llu xor=%llu\n", N, count, sum, xors);
  return 0;
}
