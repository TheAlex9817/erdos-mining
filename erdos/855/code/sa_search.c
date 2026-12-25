/* Independent simulated-annealing search for an admissible k-tuple in [0,M-1]
   (indices i represent even integers 2*i). Fixed target k and M. Single thread.
   Usage: search_sa k M moves T0 T1 weight_mode seed out_tuple
   Prints best alive count; if >=k writes a k-tuple (even integers) to out_tuple. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
static int M,K,NP,primes[4096],sres[4096],cc[40000],best_s[4096];
static double cw[4097];
static uint64_t rs=88172645463325252ULL;
static inline uint64_t xr(){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return rs;}
static inline double ur(){return (xr()>>11)*(1.0/9007199254740992.0);}
static void init_primes(int k){NP=0;for(int n=3;n<=k;n+=2){int ok=1;for(int d=3;d*d<=n;d+=2)if(n%d==0){ok=0;break;}if(ok)primes[NP++]=n;}}
static void build_c(){memset(cc,0,sizeof(int)*M);for(int pi=0;pi<NP;pi++){int p=primes[pi],r=sres[pi];for(int i=r;i<M;i+=p)cc[i]++;}}
static int countS(){int s=0;for(int i=0;i<M;i++)if(cc[i]==0)s++;return s;}
static int pickprime(){double u=ur()*cw[NP];int lo=0,hi=NP-1;while(lo<hi){int mid=(lo+hi)>>1;if(cw[mid+1]<=u)lo=mid+1;else hi=mid;}return lo;}
int main(int argc,char**argv){
 if(argc<9){fprintf(stderr,"usage: %s k M moves T0 T1 weight_mode seed out_tuple\n",argv[0]);return 1;}
 K=atoi(argv[1]); M=atoi(argv[2]); long long moves=atoll(argv[3]); double T0=atof(argv[4]); double T1=atof(argv[5]); int wmode=atoi(argv[6]); int seed=atoi(argv[7]); const char*out=argv[8];
 rs ^= (uint64_t)seed*0x9e3779b97f4a7c15ULL;
 init_primes(K);
 cw[0]=0; for(int pi=0;pi<NP;pi++){double w=(wmode==0)?1.0:(wmode==1?1.0/primes[pi]:(wmode==2?1.0/sqrt(primes[pi]):1.0/((double)primes[pi]*primes[pi]))); cw[pi+1]=cw[pi]+w;}
 for(int pi=0;pi<NP;pi++) sres[pi]=1+xr()%(primes[pi]-1);
 build_c(); int S=countS(); int best=S; memcpy(best_s,sres,NP*sizeof(int));
 double cool=pow(T1/T0,1.0/(double)moves); double T=T0; long long acc=0;
 for(long long m=0;m<moves;m++){
   int pi=pickprime(); int p=primes[pi], old=sres[pi];
   int r=1+xr()%(p-1); if(r==old) continue;
   int cnt1old=0,cnt0new=0;
   for(int i=old;i<M;i+=p) if(cc[i]==1) cnt1old++;
   for(int i=r;i<M;i+=p) if(cc[i]==0) cnt0new++;
   int delta=cnt1old-cnt0new; int accept=0;
   if(delta>=0) accept=1; else if(ur()<exp((double)delta/T)) accept=1;
   if(accept){acc++; for(int i=old;i<M;i+=p){if(cc[i]==1)S++;cc[i]--;} for(int i=r;i<M;i+=p){if(cc[i]==0)S--;cc[i]++;} sres[pi]=r; if(S>best){best=S;memcpy(best_s,sres,NP*sizeof(int));}}
   T*=cool;
 }
 memcpy(sres,best_s,NP*sizeof(int)); build_c(); S=countS();
 int changed=1;
 while(changed){changed=0; for(int pi=0;pi<NP;pi++){int p=primes[pi],old=sres[pi];int cnt1=0;static int cnt0[4096];for(int r=0;r<p;r++)cnt0[r]=0;for(int i=old;i<M;i+=p)if(cc[i]==1)cnt1++;for(int i=0;i<M;i++)if(cc[i]==0)cnt0[i%p]++;int bestr=old,bb=0;for(int r=1;r<p;r++)if(r!=old){int d=cnt1-cnt0[r];if(d>bb){bb=d;bestr=r;}}if(bb>0){for(int i=old;i<M;i+=p){if(cc[i]==1)S++;cc[i]--;}for(int i=bestr;i<M;i+=p){if(cc[i]==0)S--;cc[i]++;}sres[pi]=bestr;changed=1;}}}
 if(S>best)best=S;
 printf("k=%d M=%d moves=%lld best=%d final=%d acc=%lld wmode=%d seed=%d\n",K,M,moves,best,S,acc,wmode,seed);
 if(best>=K){
   memcpy(sres,best_s,NP*sizeof(int)); build_c();
   FILE*f=fopen(out,"w"); int got=0;
   for(int i=0;i<M && got<K;i++) if(cc[i]==0){fprintf(f,"%d%c",2*i,(got+1==K)?'\n':' ');got++;}
   fclose(f);
   return 0;
 }
 return 2;
}
