#include <bits/stdc++.h>
using namespace std;
int main(int argc,char**argv){
  long long N = atoll(argv[1]);
  long long M = (argc>2)? atoll(argv[2]) : 3*N;
  if(M<N) M=N;
  // sieve phi up to M
  vector<int> phi(M+1);
  for(long long i=0;i<=M;i++) phi[i]=(int)i;
  for(long long i=2;i<=M;i++){
    if(phi[i]==(int)i){ // prime
      for(long long j=i;j<=M;j+=i){
        phi[j]-=phi[j]/(int)i;
      }
    }
  }
  // V'(x): distinct phi(m), 1<=m<=x
  vector<char> seen(N+1,0);
  long long distinct=0;
  // V(x): totient values t<=N with preimage (scan m<=M)
  vector<char> istot(N+1,0);
  for(long long m=1;m<=M;m++){
    long long t=phi[m];
    if(t<=N && !istot[t]) istot[t]=1;
  }
  // prefix counts for V at checkpoints
  // We'll compute running distinct for V' and record checkpoints
  // checkpoints: every 1e6 up to N, and powers of 10
  set<long long> cps;
  for(long long x=1000000; x<=N; x+=1000000) cps.insert(x);
  for(long long p=10; p<=N; p*=10) cps.insert(p);
  cps.insert(N);
  // sort
  vector<long long> cp(cps.begin(),cps.end());
  sort(cp.begin(),cp.end());
  // map checkpoint -> index
  size_t ci=0;
  // running distinct
  long long vprime=0;
  // prefix sum for V
  // We'll maintain prefix count up to current m? V(x) independent of m order: V(x)=#t<=x istot. Precompute prefix array.
  vector<long long> prefV(N+1,0);
  long long acc=0;
  for(long long t=0;t<=N;t++){ if(t>0 && istot[t]) acc++; prefV[t]=acc; }
  // output header
  printf("N=%lld M=%lld\n",N,M);
  printf("checkpoint,V_prime,V,Vprime_ratio\n");
  // iterate m 1..N, update seen distinct, when m hits checkpoint record
  // But checkpoints are by x (m count), so when m==cp record
  // distinct count up to m
  set<long long> cpset(cp.begin(),cp.end());
  for(long long m=1;m<=N;m++){
    long long t=phi[m];
    if(t<=N && !seen[t]){ seen[t]=1; vprime++; }
    if(cpset.count(m)){
      long long Vv = prefV[m]; // V(m): totients <= m
      // careful: V(x) counts t<=x, and x=m here, yes prefV[m]
      double ratio = (double)Vv/(double)vprime;
      printf("%lld,%lld,%lld,%.10f\n", m, vprime, Vv, ratio);
    }
  }
  // also ensure N recorded
  if(!cpset.count(N)){
    printf("%lld,%lld,%lld,%.10f\n", N, vprime, prefV[N], (double)prefV[N]/vprime);
  }
  return 0;
}
