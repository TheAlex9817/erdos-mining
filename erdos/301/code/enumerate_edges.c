// enumerate all violations (a,b1..bk) in [1,N] with given k (argv N k), print each
#include <stdio.h>
#include <stdlib.h>
typedef __int128 i128;
static long long N; static int K; static double suf[10000];
static long long chosen[64]; static long long fa; static long long cnt=0,nodes=0;
static i128 gcd128(i128 a,i128 b){if(a<0)a=-a;while(b){i128 t=a%b;a=b;b=t;}return a;}
static void dfs(long long start,i128 p,i128 q,int ch){
 nodes++;
 if(ch==K-1){ // one term left: rem must be 1/b, b>prev
   if(p==1){ long long b=(long long)q; if(b>=start&&b<=N){cnt++; printf("%lld",fa); for(int i=0;i<ch;i++)printf(" %lld",chosen[i]); printf(" %lld\n",b);} }
   return;
 }
 if(start>N) return;
 double rem=(double)p/(double)q;
 if(suf[start]<rem-1e-9) return;
 long long lo=(long long)((q+p-1)/p); if(lo<start)lo=start;
 // b <= (K-ch)/rem roughly: need (K-ch)/b >= rem? largest sum with K-ch terms starting >=b is < (K-ch)/b... use b <= (K-ch)*q/p
 long long hi=(long long)(((i128)(K-ch)*q)/p); if(hi>N)hi=N;
 for(long long b=lo;b<=hi;b++){
   if(1.0/b+suf[b+1]<rem-1e-9) break;
   i128 np=p*b-q; if(np<=0) continue;
   i128 nq=q*b; i128 g=gcd128(np,nq); np/=g;nq/=g;
   chosen[ch]=b; dfs(b+1,np,nq,ch+1);
 }
}
int main(int argc,char**argv){
 N=atoll(argv[1]); K=atoi(argv[2]);
 suf[N+1]=0; for(long long i=N;i>=1;i--)suf[i]=suf[i+1]+1.0/i;
 for(fa=1;fa<=N/K;fa++) dfs(fa+1,1,fa,0);
 fprintf(stderr,"N=%lld k=%d edges=%lld nodes=%lld\n",N,K,cnt,nodes);
}
