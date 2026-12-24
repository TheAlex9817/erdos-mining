#include <bits/stdc++.h>
using namespace std;
int main(int argc,char** argv){
  if(argc<3){ fprintf(stderr,"usage: verify n R [dump]\n"); return 2; }
  long long n=atoll(argv[1]);
  long long Rcap=atoll(argv[2]);
  if(n==1){
    // a(1)=2, R=2
    if(Rcap>=2){ printf("FOUND v=2 match_size=1\n"); return 0; }
    printf("NOTFOUND last_v=1 match_size=0\n"); return 1;
  }
  double ln=log((double)n);
  long long MAXV=Rcap+2;
  if(MAXV < n+2) MAXV=n+2;
  long long MAXE=(long long)(MAXV*(ln+3.0))+ (n*4);
  vector<int> matchU(n+1,0), matchV(MAXV,0), head(MAXV,-1);
  vector<int> to(MAXE), nxt(MAXE);
  vector<long long> hval(n), hidx(n);
  for(long long i=1;i<=n;i++){ hval[i-1]=((n/i)+1)*i; hidx[i-1]=i; }
  auto sift=[&](long long i,long long sz){ while(true){ long long l=2*i+1,r=2*i+2,smallest=i; if(l<sz && hval[l]<hval[smallest]) smallest=l; if(r<sz && hval[r]<hval[smallest]) smallest=r; if(smallest!=i){ swap(hval[i],hval[smallest]); swap(hidx[i],hidx[smallest]); i=smallest;} else break;} };
  for(long long i=n/2;i>=0;i--) sift(i,n);
  vector<int> q(MAXV);
  vector<int> visitedU(n+1,0), parentU(n+1,0);
  vector<int> divs(n+1);
  int visit_token=0;
  long long match_size=0, v=n, edge_cnt=0;
  while(match_size<n && v < Rcap){
    v++;
    if(v>=MAXV){ fprintf(stderr,"MAXV too small\n"); return 3; }
    int div_cnt=0;
    while(hval[0]==v){
      int j=(int)hidx[0];
      divs[div_cnt++]=j;
      hval[0]=v+j;
      sift(0,n);
    }
    if(div_cnt==0) continue;
    sort(divs.begin(),divs.begin()+div_cnt,greater<int>());
    for(int i=0;i<div_cnt;i++){
      int j=divs[i];
      if(edge_cnt>=MAXE){ fprintf(stderr,"MAXE too small\n"); return 3; }
      to[edge_cnt]=j; nxt[edge_cnt]=head[v]; head[v]=edge_cnt++;
    }
    visit_token++;
    int qh=0,qt=0; q[qt++]=(int)v;
    int unmatched_j=0;
    while(qh<qt){
      int currv=q[qh++];
      for(int e=head[currv];e!=-1;e=nxt[e]){
        int j=to[e];
        if(visitedU[j]!=visit_token){
          visitedU[j]=visit_token; parentU[j]=currv;
          if(matchU[j]==0){ unmatched_j=j; break; }
          else q[qt++]=matchU[j];
        }
      }
      if(unmatched_j) break;
    }
    if(unmatched_j){
      int currj=unmatched_j;
      while(true){
        int prevv=parentU[currj];
        if(prevv==(int)v){ matchU[currj]=prevv; matchV[prevv]=currj; break; }
        int jprev=matchV[prevv];
        matchU[currj]=prevv; matchV[prevv]=currj;
        currj=jprev;
      }
      match_size++;
    }
  }
  if(match_size>=n){
    printf("FOUND v=%lld match_size=%lld\n",v,match_size);
    if(argc>=4){
      FILE* f=fopen(argv[3],"w");
      for(long long r=n+1;r<=v;r++) if(matchV[r]!=0) fprintf(f,"%lld %d\n",r,matchV[r]);
      fclose(f);
    }
    return 0;
  } else {
    printf("NOTFOUND last_v=%lld match_size=%lld\n",v,match_size);
    return 1;
  }
}
