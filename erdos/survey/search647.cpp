#include <bits/stdc++.h>
using namespace std;
int main(int argc,char**argv){
  long long X = argc>1? atoll(argv[1]) : 1000000000LL;
  const int SEG = 1<<24;
  int lim = (int)sqrtl((long double)X)+1;
  vector<char> comp(lim+1,0); vector<int> primes;
  for(int i=2;i<=lim;i++){ if(!comp[i]){ primes.push_back(i); for(long long j=1LL*i*i;j<=lim;j+=i) comp[j]=1; } }
  vector<uint16_t> tau(SEG);
  vector<long long> rem(SEG);
  long long M = 0; long long found = -1;
  for(long long L=1; L<=X; L+=SEG){
    long long R = min(X, L+SEG-1); int len = (int)(R-L+1);
    for(int i=0;i<len;i++){ tau[i]=1; rem[i]=L+i; }
    for(int p: primes){
      if(1LL*p*p > R) break;
      long long start = ((L+p-1)/p)*p;
      for(long long m=start; m<=R; m+=p){
        int idx=(int)(m-L); int e=0;
        while(rem[idx]%p==0){ rem[idx]/=p; e++; }
        tau[idx] = (uint16_t)(tau[idx]*(e+1));
      }
    }
    for(int i=0;i<len;i++){
      long long m=L+i;
      if(rem[i]>1) tau[i] = (uint16_t)(tau[i]*2);
      if(m>24 && M <= m+2){ printf("FOUND %lld\n", m); fflush(stdout); if(found<0) found=m; }
      long long val = m + (long long)tau[i];
      if(val>M) M=val;
    }
  }
  if(found<0) printf("none in [25,%lld]; running M=%lld\n", X, M);
  return 0;
}
