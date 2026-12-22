#include <bits/stdc++.h>
using namespace std;
int p,t; int A[32]; unsigned int seen; long long nodes,nodecap; vector<int> ord; bool aborted;
bool dfs(int used,int sum,int depth){
  if(++nodes>nodecap){aborted=true;return false;}
  if(depth==t) return true;
  vector<pair<int,int>> cand;
  for(int i=0;i<t;i++) if(!(used>>i&1)){
    int ns=(sum+A[i])%p; if((seen>>ns)&1) continue;
    seen|=1u<<ns; int freecnt=0;
    for(int j=0;j<t;j++) if(j!=i && !(used>>j&1)){int ns2=(ns+A[j])%p; if(!((seen>>ns2)&1)) freecnt++;}
    seen&=~(1u<<ns); cand.push_back({freecnt,i});
  }
  sort(cand.begin(),cand.end());
  for(auto [fc,i]:cand){
    int ns=(sum+A[i])%p; seen|=1u<<ns; ord.push_back(A[i]);
    if(dfs(used|(1<<i),ns,depth+1)) return true;
    ord.pop_back(); seen&=~(1u<<ns);
    if(aborted) return false;
  }
  return false;
}
bool isRep(const vector<int>& aset){
  vector<int> base=aset; sort(base.begin(),base.end());
  for(int c=2;c<p;c++){
    vector<int> cur; for(int x:aset) cur.push_back((int)((long long)c*x%p));
    sort(cur.begin(),cur.end()); if(cur<base) return false;
  }
  return true;
}
int main(int argc,char**argv){
  p=atoi(argv[1]); int tmin=argc>2?atoi(argv[2]):13, tmax=argc>3?atoi(argv[3]):p-4;
  nodecap=argc>4?atoll(argv[4]):200000000LL; int orbit=argc>5?atoi(argv[5]):0;
  long long total=0,fails=0,unknown=0,maxnodes=0;
  for(int tt=tmin;tt<=tmax;tt++){
    t=tt; long long sets=0,bad=0,unk=0,mx=0;
    vector<int> idx(t); for(int i=0;i<t;i++) idx[i]=i+1;
    while(true){
      vector<int> vals(idx.begin(),idx.end());
      if(!orbit || isRep(vals)){
        for(int i=0;i<t;i++) A[i]=idx[i];
        sort(A,A+t,greater<int>());
        seen=0; nodes=0; ord.clear(); aborted=false;
        bool ok=dfs(0,0,0);
        sets++; total++;
        if(ok){ printf("OK p=%d t=%d A=",p,t); for(int i=0;i<t;i++) printf("%d ",A[i]); printf("ORD="); for(int x:ord) printf("%d ",x); printf("nodes=%lld\n",nodes); }
        else if(aborted){ unk++; unknown++; printf("UNKNOWN p=%d t=%d A=",p,t); for(int i=0;i<t;i++) printf("%d ",A[i]); printf("\n"); }
        else { bad++; fails++; printf("FAIL p=%d t=%d A=",p,t); for(int i=0;i<t;i++) printf("%d ",A[i]); printf("nodes=%lld\n",nodes); }
        mx=max(mx,nodes); if(nodes>maxnodes) maxnodes=nodes;
      }
      int j=t-1;
      while(j>=0 && idx[j]==(p-1)-(t-1-j)) j--;
      if(j<0) break;
      idx[j]++; for(int l=j+1;l<t;l++) idx[l]=idx[l-1]+1;
    }
    printf("p=%d t=%d reps=%lld fails=%lld unknown=%lld maxnodes=%lld\n",p,t,sets,bad,unk,mx); fflush(stdout);
  }
  printf("DONE p=%d total=%lld fails=%lld unknown=%lld maxnodes=%lld\n",p,total,fails,unknown,maxnodes);
}
