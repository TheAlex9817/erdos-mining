#include <bits/stdc++.h>
using namespace std;
int main(int argc,char**argv){
  long long N=atoll(argv[1]);
  int sq=(int)sqrt((double)N)+2;
  vector<char> isp(sq+1,1); isp[0]=isp[1]=0;
  for(int i=2;(long long)i*i<=sq;i++) if(isp[i]) for(int j=i*i;j<=sq;j+=i) isp[j]=0;
  vector<int> primes; for(int i=2;i<=sq;i++) if(isp[i]) primes.push_back(i);
  long long exc=0, last=0;
  for(long long n=0;n<=N;n++){
    bool rep=false;
    for(int p: primes){
      if((long long)p*p>n) break;
      long long mod = n % ((long long)p*p);
      if(mod < p){ rep=true; break; }
    }
    if(!rep){ exc++; last=n; }
  }
  printf("N %lld TOTAL_EXC %lld LAST_EXC %lld\n", N, exc, last);
  return 0;
}
