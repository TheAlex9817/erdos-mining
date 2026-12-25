/* Independent verification for Erdos #436 a(10) lower bound witness:
   chi(q) = 0 for q=3,5; chi(q)=1 for every other prime q; chi(n)=sum v_q(n)chi(q) mod 10.
   Check that no r in [1, X-1] has chi(r)=chi(r+1)=0, where X=1200000000.
   Different implementation from compute (which uses a global prime-power sieve):
   this program uses a segmented sieve with explicit cofactor division. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>

int main(int argc, char** argv){
    uint64_t X = argc>1 ? strtoull(argv[1],0,10) : 1200000000ULL;
    const int K=10;
    uint64_t sq=(uint64_t)sqrt((long double)X)+2; while(sq*sq<X) sq++;
    char *comp=calloc(sq+1,1);
    uint32_t *primes=malloc(sizeof(uint32_t)*(sq+1));
    uint32_t np=0;
    for(uint64_t i=2;i<=sq;i++){
        if(!comp[i]){ primes[np++]=(uint32_t)i; if(i*i<=sq) for(uint64_t j=i*i;j<=sq;j+=i) comp[j]=1; }
    }
    free(comp);
    const uint32_t S=1u<<20;
    uint32_t *rem=malloc(sizeof(uint32_t)*S);
    uint8_t *val=malloc(sizeof(uint8_t)*S);
    uint64_t first=0;
    int have_prev=0; uint8_t prev_last=0; uint64_t prev_n=0;
    for(uint64_t lo=1; lo<=X && !first; lo+=S){
        uint64_t hi=lo+S-1; if(hi>X) hi=X;
        uint32_t len=(uint32_t)(hi-lo+1);
        for(uint32_t i=0;i<len;i++){ rem[i]=(uint32_t)(lo+i); val[i]=0; }
        for(uint32_t pi=0; pi<np; pi++){
            uint64_t p=primes[pi];
            if(p*p>hi) break;
            int lab = (p==3 || p==5) ? 0 : 1;
            uint64_t m=(lo + p - 1)/p*p;
            for(; m<=hi; m+=p){
                uint32_t idx=(uint32_t)(m-lo);
                uint32_t e=0;
                while(rem[idx]%p==0){ rem[idx]/=(uint32_t)p; e++; }
                if(lab) val[idx]=(uint8_t)((val[idx]+e)%K);
            }
        }
        for(uint32_t i=0;i<len;i++){
            if(rem[i]>1){
                // residual is a prime > sqrt(hi) > 5, so label 1
                val[i]=(uint8_t)((val[i]+1)%K);
            }
        }
        if(have_prev && prev_last==0 && val[0]==0){ first=prev_n; break; }
        for(uint32_t i=0;i+1<len;i++){
            if(val[i]==0 && val[i+1]==0){ first=lo+i; break; }
        }
        have_prev=1; prev_last=val[len-1]; prev_n=hi;
    }
    if(first) printf("FAIL: zero pair at r=%llu\n",(unsigned long long)first);
    else printf("PASS: no zero pair r in [1, %llu]\n",(unsigned long long)(X-1));
    return first?1:0;
}
