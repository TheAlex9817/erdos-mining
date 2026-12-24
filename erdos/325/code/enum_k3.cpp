// Enumerate distinct sums a^k+b^k+c^k (0<=a<=b<=c) up to X for k=3,4,5.
// Usage: ./enum_k3 K X [out_sorted_path]
// Writes bitset of size X+1 (1 byte per value) to stdout? Instead writes counts to stderr and sorted list to file if given.
// We implement generic via template-less runtime k.
#include <bits/stdc++.h>
using namespace std;
int main(int argc, char** argv){
  int k = atoi(argv[1]);
  long long X = atoll(argv[2]);
  const char* outpath = (argc>=4)? argv[3] : nullptr;
  // precompute powers
  // max base c: c^k <= X
  int maxc=0;
  while(true){ long long p=1; for(int i=0;i<k;i++) p*= (maxc+1); if(p>X && maxc>0) break; maxc++; if(maxc>1000000) break; }
  // ensure maxc such that maxc^k <= X
  while(true){ long long p=1; for(int i=0;i<k;i++) p*=(long long)maxc; if(p<=X) break; maxc--; }
  // powers array 0..maxc
  vector<long long> pw(maxc+1);
  for(int i=0;i<=maxc;i++){ long long p=1; for(int j=0;j<k;j++) p*=(long long)i; pw[i]=p; }
  // bitset
  vector<char> bs(X+1,0);
  // enumerate a<=b<=c
  long long ntrip=0;
  for(int a=0;a<=maxc;a++){
    for(int b=a;b<=maxc;b++){
      long long s2=pw[a]+pw[b];
      if(s2>X) break;
      for(int c=b;c<=maxc;c++){
        long long s=s2+pw[c];
        if(s>X) break;
        if(!bs[s]){ bs[s]=1; }
        ntrip++;
      }
    }
  }
  // count
  long long cnt=0;
  for(long long i=0;i<=X;i++) if(bs[i]) cnt++;
  fprintf(stderr,"k=%d X=%lld maxc=%d triples=%lld distinct_count=%lld\n", k, X, maxc, ntrip, cnt);
  // checkpoints 10^j
  for(long long j=1; ; j*=10){
    if(j>X) break;
    long long c2=0; for(long long i=0;i<=j;i++) if(bs[i]) c2++;
    printf("X=%lld count=%lld\n", j, c2);
    if(j==X) break;
  }
  if(outpath){
    FILE* f=fopen(outpath,"w");
    for(long long i=0;i<=X;i++) if(bs[i]) fprintf(f,"%lld\n", i);
    fclose(f);
  }
  return 0;
}