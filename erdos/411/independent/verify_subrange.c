#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <math.h>

static int isqrt_ull(unsigned long long x){ unsigned long long r=(unsigned long long)sqrtl((long double)x); while (r*r>x) --r; while ((r+1)*(r+1)<=x) ++r; return (int)r; }

int main(int argc,char**argv){
  if(argc!=4){ fprintf(stderr,"usage: %s L R OUTPUT\n",argv[0]); return 2; }
  unsigned long long L=strtoull(argv[1],NULL,10), R=strtoull(argv[2],NULL,10);
  if(L==0||R<L){ fprintf(stderr,"bad range\n"); return 2; }
  int bound=isqrt_ull(2ULL*R)+2;
  /* sieve primes up to bound */
  char *comp=calloc(bound+1,1);
  int pc=0;
  for(int i=2;i<=bound;++i) if(!comp[i]){ ++pc; for(int j=i*2;j<=bound;j+=i) comp[j]=1; }
  unsigned int *primes=malloc(pc*sizeof(unsigned int));
  int k=0; for(int i=2;i<=bound;++i) if(!comp[i]) primes[k++]=i;
  free(comp);

  FILE *out=fopen(argv[3],"w");
  if(!out){ fprintf(stderr,"output error\n"); return 1; }
  unsigned long long found=0;
  for(unsigned long long m=L;m<=R;++m){
    unsigned long long pm=m, tmp=m, res=m;
    for(int i=0;i<k && (unsigned long long)primes[i]*primes[i]<=tmp;++i){
      if(tmp%primes[i]==0){
        res -= res/primes[i];
        while(tmp%primes[i]==0) tmp/=primes[i];
      }
    }
    if(tmp>1) res -= res/tmp;
    pm=res;
    unsigned long long n=m+pm;
    unsigned long long tmp2=n, res2=n;
    for(int i=0;i<k && (unsigned long long)primes[i]*primes[i]<=tmp2;++i){
      if(tmp2%primes[i]==0){
        res2 -= res2/primes[i];
        while(tmp2%primes[i]==0) tmp2/=primes[i];
      }
    }
    if(tmp2>1) res2 -= res2/tmp2;
    if(pm+res2==m){ fprintf(out,"%llu\n",m); ++found; }
  }
  fclose(out);
  fprintf(stderr,"range=%llu..%llu primes=%d solutions=%llu\n",L,R,k,found);
  free(primes);
  return 0;
}
