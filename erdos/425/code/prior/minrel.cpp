// Minimal relations in [1,N]: supports X u Y with X, Y disjoint, |X| = |Y| = k <= K and equal products, that contain no smaller support.
// Usage: minrel N K file  -> one line for each support (increasing integers). Primes > N/2 are left out (they are in no relation).
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <algorithm>
#include <map>
#include <set>
#include <unordered_set>
using namespace std; typedef unsigned __int128 M;
struct H{size_t operator()(const M&m)const{unsigned long long a=m,b=m>>64;a^=b*0x9E3779B97F4A7C15ULL;a^=a>>31;a*=0xBF58476D1CE4E5B9ULL;return a^a>>29;}};
int main(int c,char**v){if(c<4){fprintf(stderr,"usage: minrel N K file\n");return 2;}int N=atoi(v[1]),K=atoi(v[2]);FILE*f=fopen(v[3],"w");if(!f){perror(v[3]);return 2;}
  vector<int>U;for(int x=1;x<=N;x++){bool p=x>1;for(int d=2;d*d<=x;d++)if(x%d==0)p=false;if(!(p&&2*x>N))U.push_back(x);}
  int n=U.size();unordered_set<M,H> S;
  for(int k=2;k<=K;k++){vector<pair<unsigned,M>>L;vector<int>id(k);
    // all k-subsets
    for(int i=0;i<k;i++)id[i]=i;
    while(1){unsigned p=1;M m=0;for(int i:id){p*=U[i];m|=(M)1<<i;}L.push_back({p,m});int j=k-1;while(j>=0&&id[j]==n-k+j)j--;if(j<0)break;id[j]++;for(int t=j+1;t<k;t++)id[t]=id[t-1]+1;}
    sort(L.begin(),L.end(),[](auto&a,auto&b){return a.first<b.first;});
    vector<M> fresh;unordered_set<M,H> vis;
    for(size_t i=0,j;i<L.size();i=j){j=i;while(j<L.size()&&L[j].first==L[i].first)j++;
      for(size_t x=i;x<j;x++)for(size_t y=i;y<x;y++)if(!(L[x].second&L[y].second)){M m=L[x].second|L[y].second;
        // absorption: a proper subset with 4 (or 6, if k=4) elements is already in S
        int e[8],q=0;for(int b=0;b<n;b++)if(m>>b&1)e[q++]=b;bool ab=false;
        for(unsigned s=1;s<(1u<<q)-1&&!ab;s++){int w=__builtin_popcount(s);if(w!=4&&w!=6)continue;M t=0;for(int b=0;b<q;b++)if(s>>b&1)t|=(M)1<<e[b];if(S.count(t))ab=true;}
        if(!ab&&vis.insert(m).second)fresh.push_back(m);}}
    for(M m:fresh){S.insert(m);bool pr=true;for(int b=0;b<n;b++)if(m>>b&1){fprintf(f,pr?"%d":" %d",U[b]);pr=false;}fputc('\n',f);}
    fprintf(stderr,"N=%d k=%d new=%zu\n",N,k,fresh.size());}
  fclose(f);}
