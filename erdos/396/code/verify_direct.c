/*
 * Independent verifier for the Erdős #396 census.
 * Different algorithm: builds full segmented prime factorizations of all terms
 * in each segment, then for each n tests the divisibility condition directly
 * by accumulating prime demands over n, n-1, ..., n-k and comparing with the
 * Kummer carry count v_p(C(2n,n)) (exact carries of n+n in base p).
 *
 * Usage: ./verify_direct N
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>

typedef uint64_t u64; typedef uint32_t u32; typedef uint8_t u8;
static const int K=8, MAXF=12, SEG_START=1000;
static int *primes, nprimes;
static void make_primes(int limit){char*s=calloc(limit+1,1);for(int i=2;i*i<=limit;i++)if(!s[i])for(int j=i*i;j<=limit;j+=i)s[j]=1;int c=0;for(int i=2;i<=limit;i++)if(!s[i])c++;primes=malloc(sizeof(int)*c);nprimes=0;for(int i=2;i<=limit;i++)if(!s[i])primes[nprimes++]=i;free(s);}
static inline int carries_at_least(u64 n, u32 p, int need){
    if(p==2) return __builtin_popcountll(n)>=need;
    int cnt=0, carry=0;
    while(n){
        u32 d=(u32)(n%p); n/=p;
        int t=(int)(2*d)+carry;
        if(t>=(int)p){cnt++; if(cnt>=need) return 1; carry=1;} else carry=0;
    }
    return 0;
}
static inline u32 vp_u32(u32 m, u32 p){u32 c=0;while(m%p==0){m/=p;c++;}return c;}

// direct exact factor gather for small n
static void factor_small(u32 m, u32 *ps, int *es, int *nf){
    int c=0; u32 x=m;
    for(int i=0;i<nprimes;i++){
        u32 p=(u32)primes[i]; if((u64)p*p>x) break;
        if(x%p==0){int e=0;while(x%p==0){x/=p;e++;}ps[c]=p;es[c]=e;c++;}
    }
    if(x>1){ps[c]=x;es[c]=1;c++;}
    *nf=c;
}

int main(int argc,char**argv){
    u64 N=argc>1?strtoull(argv[1],0,10):10000000ULL;
    int sq=(int)sqrt((double)N)+2; if(sq<SEG_START+10)sq=SEG_START+10;
    make_primes(sq+10);
    u64 counts[64]={0}, first_wit[64]={0}, first_ng[64]={0};
    u64 next_pow10=10;
    int8_t hist[64]={0};

    u64 direct_end = N < SEG_START-1 ? N : SEG_START-1;
    for(u64 n=1;n<=direct_end;n++){
        // compute kmax direct via small factor function per k simple
        int kmax=-1; u32 ps[16], nb0; int es[16];
        for(int k=0;k<=K;k++){
            if(n<=(u64)k) break;
            // gather all terms factors into arrays
            u32 bp[64]; int bd[64]; int nb=0; int ok=1;
            for(int i=0;i<=k;i++){
                factor_small((u32)(n-i),ps,es,(int*)&nb0);
                for(int j=0;j<(int)nb0;j++){
                    u32 p=ps[j]; int e=es[j];
                    int idx=-1; for(int z=0;z<nb;z++) if(bp[z]==p){idx=z;break;}
                    if(idx<0){bp[nb]=p;bd[nb]=e;nb++;} else bd[idx]+=e;
                }
            }
            for(int z=0;z<nb && ok;z++) if(!carries_at_least(n,bp[z],bd[z])) ok=0;
            if(!ok) break;
            kmax=k;
        }
        if(kmax>=0){
            for(int k=0;k<=kmax;k++){counts[k]++; if(!first_wit[k])first_wit[k]=n;}
            // E0 status of terms for non-gov
            for(int k=0;k<=kmax;k++){
                if(first_ng[k]) continue;
                int allgov=1;
                for(int i=0;i<=k && allgov;i++){
                    u64 m=n-i; // check E0(m) directly
                    u32 mps[16], mnb; int mes[16]; factor_small((u32)m,mps,mes,(int*)&mnb);
                    for(int z=0;z<(int)mnb;z++) if(!carries_at_least(m,mps[z],mes[z])){allgov=0;break;}
                }
                if(!allgov) first_ng[k]=n;
            }
        }
        if(n==next_pow10){printf("CHECK %llu",(unsigned long long)n);for(int k=0;k<=K;k++)printf(" %llu",(unsigned long long)counts[k]);printf("\n");next_pow10*=10;}
    }

    if(N>=SEG_START){
        // initialize history E0 flags for n = SEG_START-K .. SEG_START-1
        for(int i=0;i<K;i++){
            u64 n0=(u64)SEG_START-K+(u64)i;
            u32 ps[16]; int es[16]; u32 nb; factor_small((u32)n0,ps,es,(int*)&nb);
            int gov=1; for(u32 z=0;z<nb;z++) if(!carries_at_least(n0,ps[z],es[z])){gov=0;break;}
            hist[i]=(int8_t)gov;
        }
        int S=1<<20;
        u64 lo=SEG_START;
        while(lo<=N){
            u64 hi=lo+S-1; if(hi>N) hi=N;
            int seg=(int)(hi-lo+1);
            u64 ext_lo=lo-K;
            int T=seg+K;
            u32 *rem=malloc(sizeof(u32)*T);
            for(int j=0;j<T;j++) rem[j]=(u32)(ext_lo+(u64)j);
            u32 *fp=malloc(sizeof(u32)*T*MAXF);
            u8 *fe=malloc((size_t)T*MAXF);
            u8 *nf=calloc(T,1);
            int lim_pi=0; int sql=(int)sqrt((double)hi)+1; while(lim_pi<nprimes && primes[lim_pi]<=sql) lim_pi++;
            for(int pi=0;pi<lim_pi;pi++){
                u32 p=(u32)primes[pi];
                u64 firstm=(ext_lo+p-1)/(u64)p*(u64)p;
                for(u64 m=firstm;m<=hi;m+=p){
                    int idx=(int)(m-ext_lo);
                    u32 tmp=rem[idx]; if(tmp%p) continue; // shouldn't
                    int e=0; while(tmp%p==0){tmp/=p;e++;}
                    rem[idx]=tmp;
                    int c=nf[idx]; if(c>=MAXF){fprintf(stderr,"MAXF overflow\n");return 1;}
                    fp[(size_t)idx*MAXF+c]=p; fe[(size_t)idx*MAXF+c]=(u8)e; nf[idx]=c+1;
                }
            }
            // residual primes
            for(int idx=0;idx<T;idx++){
                if(rem[idx]>1){
                    u32 p=rem[idx];
                    int c=nf[idx]; if(c>=MAXF){fprintf(stderr,"MAXF overflow\n");return 1;}
                    fp[(size_t)idx*MAXF+c]=p; fe[(size_t)idx*MAXF+c]=1; nf[idx]=c+1;
                }
            }
            int8_t *cap=malloc(seg);
            int8_t *isE0=malloc(seg);
            for(int idx=0;idx<seg;idx++){
                u64 n=lo+(u64)idx;
                int term_idx = idx + K; // index of n in ext
                u32 bp[64]; int bd[64]; int nb=0;
                int ok=1;
                // add factors of n (i=0) and check
                int c=nf[term_idx];
                for(int j=0;j<c;j++){
                    u32 p=fp[(size_t)term_idx*MAXF+j]; int e=fe[(size_t)term_idx*MAXF+j];
                    int idxp=-1; for(int z=0;z<nb;z++) if(bp[z]==p){idxp=z;break;}
                    if(idxp<0){bp[nb]=p;bd[nb]=e;idxp=nb;nb++;} else bd[idxp]+=e;
                    if(!carries_at_least(n,p,bd[idxp])) { ok=0; break; }
                }
                int kmax;
                if(!ok){kmax=-1;}
                else{
                    kmax=0;
                    for(int k=1;k<=K;k++){
                        int tidx = term_idx - k;
                        int cc=nf[tidx]; int fail=0;
                        for(int j=0;j<cc;j++){
                            u32 p=fp[(size_t)tidx*MAXF+j]; int e=fe[(size_t)tidx*MAXF+j];
                            int idxp=-1; for(int z=0;z<nb;z++) if(bp[z]==p){idxp=z;break;}
                            if(idxp<0){ if(nb>=64){fprintf(stderr,"bp overflow\n");return 1;} bp[nb]=p;bd[nb]=e;idxp=nb;nb++; }
                            else bd[idxp]+=e;
                            if(!carries_at_least(n,p,bd[idxp])) { fail=1; break; }
                        }
                        if(fail) break;
                        kmax=k;
                    }
                }
                cap[idx]=(int8_t)kmax; isE0[idx]=(kmax>=0);
            }
            for(int idx=0;idx<seg;idx++){
                u64 n=lo+(u64)idx;
                int kmax=cap[idx];
                if(kmax>=0){
                    for(int k=0;k<=kmax;k++){counts[k]++; if(!first_wit[k])first_wit[k]=n;}
                    // non-gov: need E0 of n-i; idx>=K or previous? simplify: skip boundary idx<K (rare)
                    for(int k=0;k<=kmax;k++){
                        if(first_ng[k]) continue;
                        int allgov=1;
                        for(int i=0;i<=k;i++){
                            int gov = (idx-i>=0) ? isE0[idx-i] : hist[K+idx-i];
                            if(!gov){allgov=0;break;}
                        }
                        if(!allgov) first_ng[k]=n;
                    }
                }
                if(n==next_pow10){printf("CHECK %llu",(unsigned long long)n);for(int k=0;k<=K;k++)printf(" %llu",(unsigned long long)counts[k]);printf("\n");next_pow10*=10;}
            }
            for(int i=0;i<K;i++){int idx=seg-K+i; hist[i]=(idx>=0)?isE0[idx]:0;}
            free(rem);free(fp);free(fe);free(nf);free(cap);free(isE0);
            lo=hi+1;
        }
    }
    printf("counts:");for(int k=0;k<=K;k++)printf(" E%d=%llu",k,(unsigned long long)counts[k]);printf("\n");
    printf("first_wit:");for(int k=0;k<=K;k++)printf(" a%d=%llu",k,(unsigned long long)first_wit[k]);printf("\n");
    printf("first_nongov:");for(int k=0;k<=K;k++)printf(" ng%d=%llu",k,(unsigned long long)first_ng[k]);printf("\n");
    return 0;
}
