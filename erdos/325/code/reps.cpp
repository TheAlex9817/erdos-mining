#include <bits/stdc++.h>
using namespace std;
int main(int argc,char**argv){
  int k=atoi(argv[1]); long long X=atoll(argv[2]);
  int maxc=0;
  while(true){ int t=maxc+1; long long exact=1; bool o=false; for(int i=0;i<k;i++){ if(exact>X/t){o=true;break;} exact*=t;} if(o||exact>X) break; maxc=t;}
  vector<long long> pw(maxc+1); for(int i=0;i<=maxc;i++){long long p=1;for(int j=0;j<k;j++)p*=i;pw[i]=p;}
  vector<int> cnt(X+1,0);
  for(int a=0;a<=maxc;a++) for(int b=a;b<=maxc;b++){
    long long s2=pw[a]+pw[b]; if(s2>X) break;
    for(int c=b;c<=maxc;c++){ long long s=s2+pw[c]; if(s>X) break; cnt[s]++; }
  }
  // histogram of representation counts among representable
  map<int,long long> hist;
  long long total=0;
  for(long long i=0;i<=X;i++) if(cnt[i]>0){ total++; hist[cnt[i]]++; }
  fprintf(stderr,"k=%d X=%lld representable=%lld\n",k,X,total);
  for(auto&kv:hist) printf("reps=%d count=%lld\n",kv.first,kv.second);
  return 0;
}