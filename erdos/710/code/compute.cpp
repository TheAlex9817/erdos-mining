#include <bits/stdc++.h>
using namespace std;

int main(int argc, char** argv){
  if(argc<3){ fprintf(stderr,"usage: compute N_START N_END [out]\n"); return 1; }
  long long ns=atoll(argv[1]), ne=atoll(argv[2]);
  const char* outpath = argc>=4? argv[3] : nullptr;
  FILE* out = outpath? fopen(outpath,"w") : stdout;
  for(long long n=ns; n<=ne; n++){
    if(n==1){ fprintf(out,"%lld 2\n",n); fflush(out); continue; }
    double ln=log((double)n);
    long long k_est=(long long)(n*(ln+2.0)+1000.0);
    long long MAXV=n+k_est;
    long long MAXE=(long long)(MAXV*(ln+3.0));
    // safety
    MAXV*=1; 
    vector<int> matchU(n+1,0), matchV(MAXV,0), head(MAXV,-1);
    vector<int> to(MAXE), nxt(MAXE);
    vector<long long> hval(n), hidx(n);
    for(long long i=1;i<=n;i++){ hval[i-1]=((n/i)+1)*i; hidx[i-1]=i; }
    // build min heap
    auto sift=[&](long long i,long long sz){
      while(true){
        long long l=2*i+1, r=2*i+2, smallest=i;
        if(l<sz && hval[l]<hval[smallest]) smallest=l;
        if(r<sz && hval[r]<hval[smallest]) smallest=r;
        if(smallest!=i){
          swap(hval[i],hval[smallest]); swap(hidx[i],hidx[smallest]); i=smallest;
        } else break;
      }
    };
    for(long long i=n/2;i>=0;i--) sift(i,n);
    vector<int> queuev(MAXV);
    vector<int> visitedU(n+1,0), parentU(n+1,0);
    vector<int> divs(n+1);
    int visit_token=0;
    long long match_size=0, v=n, edge_cnt=0;
    long long result=0;
    while(match_size<n){
      v++;
      if(v>=MAXV){ result=-2; break; }
      int div_cnt=0;
      while(hval[0]==v){
        int j=(int)hidx[0];
        divs[div_cnt++]=j;
        hval[0]=v+j;
        sift(0,n);
      }
      if(div_cnt==0) continue;
      sort(divs.begin(), divs.begin()+div_cnt, greater<int>());
      for(int i=0;i<div_cnt;i++){
        int j=divs[i];
        if(edge_cnt>=MAXE){ result=-3; break; }
        to[edge_cnt]=j;
        nxt[edge_cnt]=head[v];
        head[v]=edge_cnt++;
      }
      if(result<0) break;
      visit_token++;
      int qh=0, qt=0;
      queuev[qt++]= (int)v;
      int unmatched_j=0;
      while(qh<qt){
        int currv=queuev[qh++];
        for(int e=head[currv]; e!=-1; e=nxt[e]){
          int j=to[e];
          if(visitedU[j]!=visit_token){
            visitedU[j]=visit_token;
            parentU[j]=currv;
            if(matchU[j]==0){ unmatched_j=j; break; }
            else queuev[qt++]=matchU[j];
          }
        }
        if(unmatched_j) break;
      }
      if(unmatched_j){
        int currj=unmatched_j;
        while(true){
          int prevv=parentU[currj];
          if(prevv==(int)v){
            matchU[currj]=prevv;
            matchV[prevv]=currj;
            break;
          }
          int jprev=matchV[prevv];
          matchU[currj]=prevv;
          matchV[prevv]=currj;
          currj=jprev;
        }
        match_size++;
      }
    }
    if(result<0){ fprintf(stderr,"FAIL n=%lld result=%lld\n",n,result); }
    else {
      result=v-n+1;
      fprintf(out,"%lld %lld\n",n,result);
      fflush(out);
    }
  }
  if(out!=stdout) fclose(out);
  return 0;
}
