#include <bits/stdc++.h>
using namespace std;
int main(int argc, char**argv){
  if(argc<2){fprintf(stderr,"usage: %s N [outfile]\n",argv[0]);return 1;}
  long long N = atoll(argv[1]);
  const char* outpath = (argc>=3)? argv[2] : nullptr;
  int sqrtN = (int)sqrt((double)N)+2;
  vector<char> isp(sqrtN+1,1); isp[0]=isp[1]=0;
  for(int i=2;(long long)i*i<=sqrtN;i++) if(isp[i]) for(int j=i*i;j<=sqrtN;j+=i) isp[j]=0;
  vector<int> primes; for(int i=2;i<=sqrtN;i++) if(isp[i]) primes.push_back(i);
  size_t words = (size_t)((N+64)/64)+2;
  vector<uint64_t> bits(words,0);
  for(int p: primes){
    long long p2 = (long long)p*p;
    for(long long base = p2; base <= N; base += p2){
      long long L = base;
      long long R = base + p - 1; if(R>N) R=N;
      size_t wL=(size_t)L>>6, bL=(size_t)L&63;
      size_t wR=(size_t)R>>6, bR=(size_t)R&63;
      if(wL==wR){
        uint64_t mask;
        if(bR==63) mask=~0ULL; else mask=(1ULL<<(bR+1))-1;
        if(bL>0) mask &= ~((1ULL<<bL)-1);
        bits[wL]|=mask;
      } else {
        if(bL==0) bits[wL]=~0ULL; else bits[wL]|= ~((1ULL<<bL)-1);
        for(size_t w=wL+1; w<wR; ++w) bits[w]=~0ULL;
        if(bR==63) bits[wR]=~0ULL; else bits[wR]|= (1ULL<<(bR+1))-1;
      }
    }
  }
  vector<long long> cps = {10LL,100,1000,10000,100000,1000000,10000000,100000000,1000000000, 200000000LL, 500000000LL, 1000000000LL};
  vector<long long> cpsf;
  for(long long c: cps) if(c<=N) cpsf.push_back(c);
  sort(cpsf.begin(),cpsf.end());
  cpsf.erase(unique(cpsf.begin(),cpsf.end()),cpsf.end());
  size_t ci=0;
  long long total_exc=0;
  long long last_exc=0;
  FILE* outf=nullptr;
  if(outpath){ outf=fopen(outpath,"w"); }
  for(long long i=0;i<=N;i++){
    int rep = (bits[(size_t)i>>6]>>((size_t)i&63))&1;
    if(!rep){ total_exc++; last_exc=i; if(outf) fprintf(outf,"%lld\n",i); }
    while(ci<cpsf.size() && i==cpsf[ci]){
      printf("CHECKPOINT %lld %lld\n", cpsf[ci], total_exc);
      fflush(stdout);
      ci++;
    }
  }
  if(outf) fclose(outf);
  printf("N %lld TOTAL_EXC %lld LAST_EXC %lld\n", N, total_exc, last_exc);
  return 0;
}
