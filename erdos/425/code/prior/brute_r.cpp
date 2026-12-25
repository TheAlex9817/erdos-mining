// F_r(n) from the DEFINITION, for any r >= 2: all products of r distinct elements of A are distinct. No lemma and no reduction.
// Usage: brute_r r Nmax.   Output: "r=R: F_r(1) F_r(2) ... F_r(Nmax)"
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <unordered_set>
using namespace std; typedef unsigned long long u; int r,F[99]; vector<int> A;
unordered_set<u> S;
bool gen(int i,int k,u p,vector<u>&nv){ if(!k){if(!S.insert(p).second)return false;nv.push_back(p);return true;}
  for(int j=i;j+k<=(int)A.size();j++)if(!gen(j+1,k-1,p*A[j],nv))return false;return true;}
bool dfs(int x,int f){if(!f)return true;if(F[x]<f)return false;
  {vector<u> nv;bool ok=gen(0,r-1,x,nv);if(ok){A.push_back(x);bool z=dfs(x-1,f-1);A.pop_back();if(z)return true;}for(u q:nv)S.erase(q);}
  return dfs(x-1,f);}
int main(int c,char**v){if(c<3){fprintf(stderr,"usage: brute_r r Nmax\n");return 2;}
  r=atoi(v[1]);int m=atoi(v[2]);if(r<2||m>40){fprintf(stderr,"r >= 2, Nmax <= 40\n");return 2;}
  printf("r=%d:",r);for(int n=1;n<=m;n++){F[n]=F[n-1]+1;S.clear();A.clear();if(!dfs(n,F[n]))F[n]--;printf(" %d",F[n]);fflush(stdout);}puts("");}
