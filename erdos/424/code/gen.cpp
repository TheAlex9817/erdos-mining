#include <bits/stdc++.h>
using namespace std;
int main(int argc,char**argv){
  long long B = argc>1 ? atoll(argv[1]) : 10000000LL;
  // spf up to B+1
  vector<int> spf(B+2);
  for(long long i=0;i<=B+1;i++) spf[i]=i;
  for(long long i=2;i*i<=B+1;i++){
    if(spf[i]==i){
      for(long long j=i*i;j<=B+1;j+=i) if(spf[j]==j) spf[j]=i;
    }
  }
  vector<char> isS(B+1,0);
  if(B>=2) isS[2]=1;
  if(B>=3) isS[3]=1;
  // helper to factor n and gen divisors
  // We'll process v from 4..B
  for(long long v=4; v<=B; v++){
    long long n=v+1;
    // factor n
    // generate prime factors
    vector<pair<long long,int>> fac;
    long long x=n;
    while(x>1){
      int p=spf[x];
      int cnt=0;
      while(x%p==0){ x/=p; cnt++; }
      fac.push_back({p,cnt});
    }
    // generate divisors
    vector<long long> divs={1};
    for(auto &pe: fac){
      long long p=pe.first; int e=pe.second;
      int sz=divs.size();
      long long pk=1;
      for(int k=1;k<=e;k++){
        pk*=p;
        for(int i=0;i<sz;i++) divs.push_back(divs[i]*pk);
      }
    }
    // check pairs
    bool ok=false;
    for(long long d: divs){
      if(d<2) continue;
      long long e=n/d;
      if(e<2) continue;
      if(d>=e) continue; // ensure d<e, distinct
      if(isS[d] && isS[e]){
        ok=true; break;
      }
    }
    if(ok) isS[v]=1;
  }
  // counts
  long long attained=0;
  for(long long v=1; v<=B; v++) if(isS[v]) attained++;
  long long missing = B - attained; // integers 1..B
  // first missing values
  vector<long long> firstMissing;
  for(long long v=1; v<=B && firstMissing.size()<100; v++) if(!isS[v]) firstMissing.push_back(v);
  // residue counts attained
  long long att0=0,att1=0,att2=0;
  for(long long v=1; v<=B; v++) if(isS[v]){
    if(v%3==0) att0++;
    else if(v%3==1) att1++;
    else att2++;
  }
  // missing by residue
  long long mis0=0,mis1=0,mis2=0;
  for(long long v=1; v<=B; v++) if(!isS[v]){
    if(v%3==0) mis0++;
    else if(v%3==1) mis1++;
    else mis2++;
  }
  printf("B=%lld attained=%lld missing=%lld density_attained=%.10f\n", B, attained, missing, (double)attained/B);
  printf("attained residues: 0=%lld 1=%lld 2=%lld\n", att0,att1,att2);
  printf("missing residues: 0=%lld 1=%lld 2=%lld\n", mis0,mis1,mis2);
  printf("first missing:");
  for(long long x: firstMissing) printf(" %lld", x);
  printf("\n");
  // write isS? optional to file for verification maybe not needed
  return 0;
}
