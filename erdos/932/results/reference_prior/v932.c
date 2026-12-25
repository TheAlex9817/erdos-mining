// independent window check for #932: Miller-Rabin primality + trial-division smoothness. Lists p in [LO,HI) with >=2 n in (p,q) all of whose prime factors are < q-p.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
typedef uint64_t u64; typedef unsigned __int128 u128;
static u64 mulm(u64 a,u64 b,u64 m){return (u128)a*b%m;}
static u64 powm(u64 a,u64 e,u64 m){u64 r=1;a%=m;while(e){if(e&1)r=mulm(r,a,m);a=mulm(a,a,m);e>>=1;}return r;}
static int isprime(u64 n){ if(n<2) return 0; static const u64 sp[]={2,3,5,7,11,13,17,19,23,29,31,37}; for(int i=0;i<12;i++){ if(n%sp[i]==0) return n==sp[i]; }
  u64 d=n-1; int s=0; while(!(d&1)){d>>=1;s++;}
  for(int i=0;i<12;i++){ u64 x=powm(sp[i],d,n); if(x==1||x==n-1) continue; int ok=0; for(int r=1;r<s;r++){ x=mulm(x,x,n); if(x==n-1){ok=1;break;} } if(!ok) return 0; } return 1; }
static int smooth_below(u64 n,u64 g){ for(u64 p=2;p<g && n>1;p++){ while(n%p==0) n/=p; } return n==1; } // divides by all integers < g (composites harmless)
int main(int c,char**v){ u64 LO=strtoull(v[1],0,10),HI=strtoull(v[2],0,10); u64 p=LO; while(!isprime(p)) p++;
  long cnt=0,pc=0;
  while(p<HI){ u64 q=p+1; while(!isprime(q)) q++; pc++; u64 g=q-p; int k=0; for(u64 n=p+1;n<q;n++) k+=smooth_below(n,g); if(k>=2){ printf("%llu %llu %d\n",(unsigned long long)p,(unsigned long long)g,k); cnt++; } p=q; }
  fprintf(stderr,"terms %ld primes %ld\n",cnt,pc); }
