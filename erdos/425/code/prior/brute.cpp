// F_4(n) from the DEFINITION: all products of 4 distinct elements of A are distinct. No lemma and no reduction.
// Only pruning: F(n) <= F(n-1) + 1 and |A cap [1,x]| <= F(x), because subsets of a good set are good.
// Usage: brute Nmax.   stdout: "n F_4(n)".   stderr: nodes, times and the set found when the value grows.
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <ctime>
using namespace std;
int F[200],n; vector<int> A,W; long long nodes;
vector<char> used; // indexed by product
bool put(int x,vector<int>&added){ int m=A.size();
  for(int i=0;i<m;i++)for(int j=i+1;j<m;j++)for(int k=j+1;k<m;k++){int p=x*A[i]*A[j]*A[k];
    if(used[p]){for(int q:added)used[q]=0;return false;} used[p]=1;added.push_back(p);} return true;}
bool dfs(int x,int left){ nodes++;
  if(!left){W=A;return true;}
  if(F[x]<left)return false;
  {vector<int> nv; if(put(x,nv)){A.push_back(x);bool r=dfs(x-1,left-1);A.pop_back();
    for(int q:nv)used[q]=0;
    if(r)return true;}}
  return dfs(x-1,left);}
int main(int c,char**v){ if(c<2){fprintf(stderr,"usage: brute Nmax\n");return 2;}
  int a=atoi(v[1]);F[0]=0;used.assign((size_t)a*a*a*a+1,0);
  for(n=1;n<=a;n++){F[n]=F[n-1]+1;nodes=0;W.clear();if(!dfs(n,F[n]))F[n]--;
    printf("%d %d\n",n,F[n]);fflush(stdout);
    fprintf(stderr,"%d %d nodes=%lld t=%.2f :",n,F[n],nodes,(double)clock()/CLOCKS_PER_SEC);for(int x:W)fprintf(stderr," %d",x);fputs("\n",stderr);}}
