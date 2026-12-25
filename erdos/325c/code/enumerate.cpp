#include <bits/stdc++.h>
using namespace std;
int main(int argc, char** argv){
  if(argc<3){ fprintf(stderr,"usage: %s K X [out_sorted_path]\n",argv[0]); return 1; }
  int k = atoi(argv[1]);
  long long X = atoll(argv[2]);
  const char* outpath = (argc>=4)? argv[3] : nullptr;
  const char* samplepath = (argc>=5)? argv[4] : nullptr;
  int maxc=0;
  while(true){
    int t=maxc+1;
    long long exact=1; bool o=false;
    for(int i=0;i<k;i++){ if(t==0){o=true;break;} if(exact > X/t){ o=true; break;} exact*=t; }
    if(o || exact>X) break;
    maxc=t;
  }
  vector<long long> pw(maxc+1);
  for(int i=0;i<=maxc;i++){ long long p=1; for(int j=0;j<k;j++) p*=(long long)i; pw[i]=p; }
  vector<char> bs(X+1,0);
  long long ntrip=0;
  long long maxgap=0;
  for(int a=0;a<=maxc;a++){
    if(a>0 && pw[a]*3 > X) break;
    for(int b=a;b<=maxc;b++){
      long long s2=pw[a]+pw[b];
      if(s2>X) break;
      if(s2 + pw[b] > X) break;
      for(int c=b;c<=maxc;c++){
        long long s=s2+pw[c];
        if(s>X) break;
        if(!bs[s]) bs[s]=1;
        ntrip++;
      }
    }
  }
  set<long long> cpset;
  long long pp=1;
  while(pp<=X){ cpset.insert(pp); pp*=10; }
  if(200000000LL<=X) cpset.insert(200000000LL);
  if(500000000LL<=X) cpset.insert(500000000LL);
  cpset.insert(X);
  vector<long long> cps(cpset.begin(),cpset.end());
  sort(cps.begin(),cps.end());
  long long running=0;
  size_t ci=0;
  vector<pair<long long,long long>> ckpt;
  long long prevrep=-1;
  vector<tuple<long long,long long,long long>> recgaps;
  // sample set bits > X/2 for representation verification
  vector<long long> firstNew, lastNew, reservoir;
  long long lower = X/2;
  mt19937_64 rng(20261233ULL);
  long long newSeen=0;
  const int SAMPLE_N=20;
  for(long long i=0;i<=X;i++){
    if(bs[i]){
      running++;
      if(i>lower){
        newSeen++;
        if((int)firstNew.size()<SAMPLE_N) firstNew.push_back(i);
        if((int)lastNew.size()<SAMPLE_N) lastNew.push_back(i);
        else { for(int q=0;q<SAMPLE_N-1;q++) lastNew[q]=lastNew[q+1]; lastNew[SAMPLE_N-1]=i; }
        if((int)reservoir.size()<SAMPLE_N) reservoir.push_back(i);
        else {
          uniform_int_distribution<long long> dist(0,newSeen-1);
          long long j=dist(rng);
          if(j<SAMPLE_N) reservoir[j]=i;
        }
      }
      if(prevrep>=0){
        long long gap=i-prevrep;
        if(gap>maxgap){
          maxgap=gap;
          if(gap>=100) recgaps.push_back(make_tuple(prevrep,i,gap));
        }
      }
      prevrep=i;
    }
    while(ci<cps.size() && i==cps[ci]){
      ckpt.push_back(make_pair(cps[ci],running));
      ci++;
    }
  }
  long long total=running;
  fprintf(stderr,"k=%d X=%lld maxc=%d triples=%lld distinct_count=%lld maxgap=%lld\n", k, X, maxc, ntrip, total, maxgap);
  for(size_t i=0;i<recgaps.size();i++){
    fprintf(stderr,"record gap: %lld %lld %lld\n", get<0>(recgaps[i]), get<1>(recgaps[i]), get<2>(recgaps[i]));
  }
  for(size_t i=0;i<ckpt.size();i++){
    printf("X=%lld count=%lld\n", ckpt[i].first, ckpt[i].second);
  }
  if(outpath && outpath[0]){
    FILE* f=fopen(outpath,"w");
    for(long long i=0;i<=X;i++) if(bs[i]) fprintf(f,"%lld\n", i);
    fclose(f);
  }
  if(samplepath){
    vector<long long> samples=firstNew;
    samples.insert(samples.end(), lastNew.begin(), lastNew.end());
    samples.insert(samples.end(), reservoir.begin(), reservoir.end());
    sort(samples.begin(), samples.end());
    samples.erase(unique(samples.begin(), samples.end()), samples.end());
    FILE* f=fopen(samplepath,"w");
    for(long long v: samples) fprintf(f,"%lld\n", v);
    fclose(f);
    fprintf(stderr, "sample_new_seen=%lld sample_written=%zu lower=%lld\n", newSeen, samples.size(), lower);
  }
  return 0;
}
