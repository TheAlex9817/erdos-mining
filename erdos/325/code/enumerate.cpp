#include <bits/stdc++.h>
using namespace std;
int main(int argc, char** argv){
  if(argc<3){ fprintf(stderr,"usage: %s K X [out_sorted_path]\n",argv[0]); return 1; }
  int k = atoi(argv[1]);
  long long X = atoll(argv[2]);
  const char* outpath = (argc>=4)? argv[3] : nullptr;
  int maxc=0;
  // max base with maxc^k <= X
  while(true){
    long long p=1; bool ov=false;
    for(int i=0;i<k;i++){ if(p > X/( (maxc+1)>0?(maxc+1):1 )) { ov=true; break;} p*=(maxc+1); }
    if(ov) break;
    // compute (maxc+1)^k
    long long pp=1; bool oo=false;
    for(int i=0;i<k;i++){ if(pp > X/(maxc+1+1)){ oo=true; break;} pp*=(maxc+1); } // rough
    maxc++;
    // recompute exact
    long long exact=1; bool o2=false;
    for(int i=0;i<k;i++){ if(exact > X/(maxc==0?1:maxc)){ o2=true;break;} exact*=maxc; }
    if(o2 || exact>X){ maxc--; break; }
    if(maxc>10000000) break;
  }
  // recompute clean maxc
  maxc=0;
  while(true){
    long long exact=1; bool o2=false;
    int t=maxc+1;
    for(int i=0;i<k;i++){ if(exact > X/t){ o2=true;break;} exact*=t; }
    if(o2 || exact>X) break;
    maxc=t;
  }
  vector<long long> pw(maxc+1);
  for(int i=0;i<=maxc;i++){ long long p=1; for(int j=0;j<k;j++) p*=(long long)i; pw[i]=p; }
  vector<char> bs(X+1,0);
  long long ntrip=0;
  for(int a=0;a<=maxc;a++){
    if(3*pw[a] > X && a>0) { /* could break if pw monotonic */ }
    if(pw[a]*3 > X){ if(a>0 && pw[a]>0) break; }
    for(int b=a;b<=maxc;b++){
      long long s2=pw[a]+pw[b];
      if(s2 > X) break;
      if(s2 + pw[b] > X && b==a) { /* min c=b */ }
      for(int c=b;c<=maxc;c++){
        long long s=s2+pw[c];
        if(s>X) break;
        if(!bs[s]) bs[s]=1;
        ntrip++;
      }
    }
  }
  // prefix counts at powers of 10
  long long cnt=0;
  long long nextp=10;
  // collect checkpoints
  vector<pair<long long,long long>> ckpt;
  for(long long i=0;i<=X;i++){
    if(bs[i]) cnt++;
    if(i==nextp-1 || i==X){ // checkpoint at i+1? we want count <= 10^j
      // handle below
    }
  }
  // simpler: compute count <= Xj for Xj powers
  cnt=0;
  long long ci=0;
  long long target=1; // 10^0? start
  // We'll iterate and record when i reaches 10^j
  vector<long long> powers;
  long long pp=1;
  while(pp<=X){ powers.push_back(pp); pp*=10; }
  size_t pi=0;
  long long running=0;
  vector<long long> ckptcounts;
  for(long long i=0;i<=X;i++){
    if(bs[i]) running++;
    if(pi<powers.size() && i==powers[pi]){
      ckptcounts.push_back(running);
      pi++;
    }
  }
  // if X not power of 10, ensure last
  if(powers.empty() || powers.back()!=X){
    // count already running at X
  }
  long long total=running;
  fprintf(stderr,"k=%d X=%lld maxc=%d triples=%lld distinct_count=%lld\n", k, X, maxc, ntrip, total);
  for(size_t i=0;i<powers.size();i++){
    printf("X=%lld count=%lld\n", powers[i], ckptcounts[i]);
  }
  if(powers.back()!=X){
    printf("X=%lld count=%lld\n", X, total);
  }
  if(outpath){
    FILE* f=fopen(outpath,"w");
    for(long long i=0;i<=X;i++) if(bs[i]) fprintf(f,"%lld\n", i);
    fclose(f);
  }
  return 0;
}