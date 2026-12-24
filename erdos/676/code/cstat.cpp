#include <bits/stdc++.h>
using namespace std;
int main(int argc,char**argv){
  long long N=atoll(argv[1]);
  int sq=(int)sqrt((double)N)+2;
  vector<char> isp(sq+1,1); isp[0]=isp[1]=0;
  for(int i=2;(long long)i*i<=sq;i++) if(isp[i]) for(int j=i*i;j<=sq;j+=i) isp[j]=0;
  vector<int> primes; for(int i=2;i<=sq;i++) if(isp[i]) primes.push_back(i);
  vector<int> c(N+1, INT_MAX);
  for(int p: primes){
    long long p2=(long long)p*p;
    // n from p2 to N
    for(long long n=p2;n<=N;n++){
      int cand = (int)((n % p2)/p) + 1;
      if(cand < c[n]) c[n]=cand;
    }
  }
  // For n < smallest p^2 (4), no representation with a>=1? p=2 p^2=4. n<4: undefined. set 0?
  // records
  int maxc=0; long long argmax=0;
  // count distribution
  map<int,long long> dist;
  for(long long n=0;n<=N;n++){
    if(c[n]==INT_MAX){ c[n]=0; }
    if(c[n]>maxc){ maxc=c[n]; argmax=n; }
    dist[c[n]]++;
  }
  printf("N %lld MAX_C %d ARGMAX %lld\n", N, maxc, argmax);
  // print top few record values: all n with c>=? threshold 10
  printf("DIST:\n");
  for(auto&kv: dist) printf("  c=%d count=%lld\n", kv.first, kv.second);
  // print n with c>=20
  printf("HIGH (c>=20):\n");
  for(long long n=0;n<=N;n++) if(c[n]>=20) printf("%lld %d\n", n, c[n]);
  return 0;
}
