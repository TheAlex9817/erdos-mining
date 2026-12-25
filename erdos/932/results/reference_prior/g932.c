// Erdős #932: primes p=p_r < X such that >=2 integers n in (p,q), q next prime, have all prime factors < q-p.
// Segmented sieve: primality (odd sieve by primes <= sqrt), and for each n: scaled log2 of its (SM)-smooth part and its largest prime factor below SM.
// A candidate n (logsum near full) with maxp < g is checked exactly by dividing out primes <= maxp.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <omp.h>
typedef uint64_t u64;
#define SM 1000
static int P[200000], np; // primes up to sqrt(X)
static int wsc[SM];
static int exact_smooth_below(u64 n,int g){ // all prime factors < g ?
  for(int i=0;i<np && P[i]<g;i++){ u64 p=P[i]; while(n%p==0) n/=p; if(n==1) return 1;} return n==1; }
int main(int argc,char**argv){
  for(int p=2;p<SM;p++) wsc[p]=(int)lround(4*log2((double)p));
  u64 LO=strtoull(argv[1],0,10), HI=strtoull(argv[2],0,10); u64 BL=argc>3?strtoull(argv[3],0,10):10000000000ULL;
  u64 L=1<<22; // segment length
  u64 R=(u64)sqrt((double)HI*1.01)+100; char*c=calloc(R+1,1); for(u64 i=2;i<=R;i++) if(!c[i]){ P[np++]=i; for(u64 j=i*i;j<=R;j+=i) c[j]=1; } free(c);
  int nsm=0; while(nsm<np && P[nsm]<SM) nsm++;
  u64 nblk=(HI-LO+BL-1)/BL; u64 *cnt=calloc(nblk,8), *pcnt=calloc(nblk,8); int maxg=0; u64 maxgp=0;
  FILE*fo=fopen(argc>4?argv[4]:"terms.txt","w");
  #pragma omp parallel
  { unsigned char *isc=malloc(L), *ls=malloc(L); unsigned char *mp=malloc(L); int lmaxg=0; u64 lmaxgp=0;
    #pragma omp for schedule(dynamic,1)
    for(u64 b=0;b<nblk;b++){
      u64 blo=LO+b*BL, bhi=blo+BL; if(bhi>HI) bhi=HI;
      // process primes p in [blo,bhi): need q = next prime (may be past bhi)
      u64 last=0; int done=0; u64 bc=0,pc=0; char buf[64];
      for(u64 s0=blo; !done; s0+=L){
        u64 s1=s0+L; // segment [s0,s1)
        memset(isc,1,L); memset(ls,0,L); memset(mp,0,L);
        for(u64 j=s0+(s0&1);j<s1;j+=2) isc[j-s0]=(j==2); for(int i=1;i<np;i++){ u64 p=P[i]; if(p*p>=s1) break; u64 st=((s0+p-1)/p)*p; if(st<p*p) st=p*p; if(!(st&1)) st+=p; for(u64 j=st;j<s1;j+=2*p) isc[j-s0]=0; }
        for(u64 j=s0;j<s1;j++) if(j<2) isc[j-s0]=0;
        int full0=(int)floor(4*log2((double)s0))-1;
        for(int i=1;i<nsm;i++){ u64 p=P[i]; int w=wsc[p]; for(u64 pe=p; pe<s1; pe*=p){ u64 st=((s0+pe-1)/pe)*pe; for(u64 j=st;j<s1;j+=pe){ ls[j-s0]+=w; mp[j-s0]=(unsigned char)(i+1); } if(pe>s1/p) break; } }
        for(u64 j=s0;j<s1;j++){
          if(isc[j-s0]){
            if(last){ // gap (last, j)
              int g=(int)(j-last);
              if(last>=blo && last<bhi){ pc++;
                if(g>lmaxg){lmaxg=g;lmaxgp=last;}
                if(g>=4){ int k=0; for(u64 n=last+1;n<j;n++){ u64 off=n-s0; // n may be in previous segment
                      // recompute for n outside current segment
                      int ok;
                      if(n>=s0){ int v=ls[off]+4*__builtin_ctzll(n); int q=mp[off]?P[mp[off]-1]:((n&1)?1:2); ok = (v+24>=full0) && q<g && exact_smooth_below(n,g); }
                      else ok = exact_smooth_below(n,g);
                      k+=ok; }
                  if(k>=2){ bc++;
                    #pragma omp critical
                    { fprintf(fo,"%llu %d %d\n",(unsigned long long)last,g,k); }
                  } } }
              if(last>=bhi){ done=1; break; }
            }
            last=j; if(j>=bhi){ done=1; break; }
          }
        }
      }
      cnt[b]=bc; pcnt[b]=pc;
    }
    #pragma omp critical
    { if(lmaxg>maxg){maxg=lmaxg;maxgp=lmaxgp;} }
  }
  fclose(fo); u64 T=0,PT=0;
  for(u64 b=0;b<nblk;b++){ T+=cnt[b]; PT+=pcnt[b]; printf("BLOCK %llu %llu terms %llu primes %llu cum_terms %llu cum_primes %llu\n",(unsigned long long)(LO+b*BL),(unsigned long long)(LO+(b+1)*BL),(unsigned long long)cnt[b],(unsigned long long)pcnt[b],(unsigned long long)T,(unsigned long long)PT);}
  printf("MAXGAP %d after %llu\n",maxg,(unsigned long long)maxgp);
}
