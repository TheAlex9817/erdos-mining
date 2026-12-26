#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <math.h>

static int is_prime(int x){ if(x<2) return 0; for(int i=2;i*i<=x;i++) if(x%i==0) return 0; return 1; }

// primes up to k
int primes[200], nprimes=0;

// for each prime index, store q and allowed residues
// We'll allocate per prime.

typedef struct { int p; unsigned long long q; int nallowed; unsigned long long *allowed; } PrimeInfo;
PrimeInfo info[200];

static int digits_count(int k,int p){ int e=0,x=k; if(x==0) return 1; while(x){x/=p;e++;} if(e==0)e=1; return e; }

// compute allowed residues for prime p: q=p^e, e=#digits of k base p (at least 1)
static void compute_info(int idx,int k){
    int p=info[idx].p;
    int e=digits_count(k,p);
    unsigned long long q=1; for(int i=0;i<e;i++) q*=p;
    info[idx].q=q;
    // enumerate digit combinations: digit i from k_i to p-1
    // first get k digits
    int kd[20]; for(int i=0;i<e;i++){ kd[i]=k%p; k/=p; } // but k modified! need copy
    // oops k passed by value already? We'll recompute carefully outside
}

int main(int argc,char**argv){
    if(argc<3){ fprintf(stderr,"usage: %s k seconds\n",argv[0]); return 1; }
    int K=atoi(argv[1]);
    int time_limit=atoi(argv[2]);
    // reset k copy
    int k=K;

    // primes
    nprimes=0;
    for(int x=2;x<=K;x++) if(is_prime(x)) primes[nprimes++]=x;

    // compute info for each prime
    for(int i=0;i<nprimes;i++){
        int p=primes[i];
        info[i].p=p;
        int e=0, kk=K;
        // digits count
        if(kk==0) e=1; else { while(kk){kk/=p;e++;} }
        if(e==0) e=1;
        unsigned long long q=1; for(int t=0;t<e;t++) q*=p;
        info[i].q=q;
        // k digits
        int kd[32]; kk=K;
        for(int t=0;t<e;t++){ kd[t]=kk%p; kk/=p; }
        // count allowed = product (p - kd[t])
        unsigned long long nallowed=1;
        for(int t=0;t<e;t++) nallowed *= (p - kd[t]);
        info[i].nallowed=(int)nallowed;
        info[i].allowed=malloc(nallowed*sizeof(unsigned long long));
        // enumerate
        // mixed radix digits ranges [kd[t], p-1]
        // use recursive or iterative
        unsigned long long idx=0;
        // iterative over product
        int ranges[32]; for(int t=0;t<e;t++) ranges[t]=p-kd[t];
        unsigned long long total=nallowed;
        for(unsigned long long combo=0;combo<total;combo++){
            unsigned long long r=0; unsigned long long rem=combo;
            unsigned long long mult=1;
            for(int t=0;t<e;t++){
                int d = kd[t] + (int)(rem % ranges[t]);
                rem /= ranges[t];
                r += (unsigned long long)d * mult;
                mult *= p;
            }
            info[i].allowed[combo]=r;
        }
    }

    // choose wheel: sort prime indices by score desc, greedy with R_LIMIT and M cap
    // compute score as double
    int order[200];
    for(int i=0;i<nprimes;i++) order[i]=i;
    // simple selection sort by score desc
    for(int i=0;i<nprimes;i++){
        for(int j=i+1;j<nprimes;j++){
            // score i vs j
            double qi=info[order[i]].q, ai=info[order[i]].nallowed;
            double qj=info[order[j]].q, aj=info[order[j]].nallowed;
            // compare (log(q/allowed)/log(q))
            double score_i = log((double)qi/(double)ai)/log((double)qi);
            double score_j = log((double)qj/(double)aj)/log((double)qj);
            if(score_j>score_i){ int tmp=order[i]; order[i]=order[j]; order[j]=tmp; }
        }
    }
    // greedy
    int wheel_idx[200], nwheel=0;
    unsigned long long M=1;
    unsigned long long R=1;
    char inwheel[200]; memset(inwheel,0,sizeof(inwheel));
    for(int s=0;s<nprimes;s++){
        int i=order[s];
        unsigned long long q=info[i].q;
        int a=info[i].nallowed;
        if(R*(unsigned long long)a <= (1ULL<<20) && M*q <= (1ULL<<62) && M*q > M){
            // check overflow
            if(M > (1ULL<<62)/q) continue;
            wheel_idx[nwheel++]=i;
            inwheel[i]=1;
            M*=q;
            R*=(unsigned long long)a;
        }
    }

    // CRT basis for wheel
    // M already product. For each wheel prime, Mi=M/q_i, basis_i = Mi * inv(Mi mod q_i) mod M
    unsigned long long basis[200];
    for(int w=0;w<nwheel;w++){
        int i=wheel_idx[w];
        unsigned long long q=info[i].q;
        unsigned long long Mi=M/q;
        // inverse of Mi mod q
        // extended gcd
        long long a=Mi % q, b=q, u=1, v=0;
        // a*u + b*v = gcd
        long long aa=a, bb=b, uu=1, vv=0, t;
        // iterative
        long long x0=1,x1=0,y0=0,y1=1;
        long long A=aa, B=bb;
        while(B!=0){
            long long qq=A/B;
            long long tmp=A; A=B; B=tmp - qq*B;
            tmp=x0; x0=x1; x1=tmp - qq*x1;
            tmp=y0; y0=y1; y1=tmp - qq*y1;
        }
        // x0 is inverse of aa mod bb if gcd 1
        long long inv = x0 % (long long)q;
        if(inv<0) inv+=q;
        unsigned long long bi = (Mi % M) * (unsigned long long)inv % M;
        basis[w]=bi;
    }

    // enumerate residues: mixed radix over wheel primes' allowed sets, in order wheel_idx
    // R total
    unsigned long long *residues=malloc(R*sizeof(unsigned long long));
    // iterative enumeration using wheel primes
    // We'll do recursion via stack of indices
    // Simpler: recursive
    // Build arrays of allowed pointers and sizes
    // We'll enumerate using a recursive function with depth nwheel
    // To avoid deep recursion, iterative mixed-radix counters
    int *radix = malloc(nwheel*sizeof(int));
    for(int w=0;w<nwheel;w++){ radix[w]=info[wheel_idx[w]].nallowed; }
    unsigned long long counters[200]; for(int w=0;w<nwheel;w++) counters[w]=0;
    unsigned long long total=R;
    for(unsigned long long combo=0;combo<total;combo++){
        // compute r
        unsigned long long r=0;
        for(int w=0;w<nwheel;w++){
            unsigned long long a = info[wheel_idx[w]].allowed[counters[w]];
            r = (r + a * basis[w]) % M;
        }
        residues[combo]=r;
        // increment mixed radix
        int carry=1;
        for(int w=0;w<nwheel && carry;w++){
            counters[w]++;
            if(counters[w] < (unsigned long long)radix[w]) carry=0;
            else { counters[w]=0; carry=1; }
        }
    }
    // sort residues
    // qsort
    int cmp(const void*a,const void*b){ unsigned long long x=*(const unsigned long long*)a, y=*(const unsigned long long*)b; return (x>y)-(x<y); }
    qsort(residues,R,sizeof(unsigned long long),cmp);

    // rest primes info indices
    int rest_idx[200], nrest=0;
    for(int i=0;i<nprimes;i++) if(!inwheel[i]) rest_idx[nrest++]=i;

    // time loop
    time_t start=time(NULL);
    time_t now;
    unsigned long long t=0;
    unsigned long long X=0;
    int blocks=0;
    int found=0;
    unsigned long long found_n=0;
    // dominate check function inline
    while(1){
        unsigned long long base=t*M;
        int block_ok=1;
        for(unsigned long long ri=0;ri<R;ri++){
            unsigned long long r=residues[ri];
            unsigned long long n=base+r;
            if(n <= (unsigned long long)K+1) continue;
            // check rest primes
            int good=1;
            for(int rr=0;rr<nrest;rr++){
                int i=rest_idx[rr];
                int p=info[i].p;
                // dominate check: for all digits of K base p, K_digit <= n_digit
                int kk=K; unsigned long long nn=n;
                while(kk>0){
                    if(kk%p > nn%p){ good=0; break; }
                    kk/=p; nn/=p;
                }
                if(!good) break;
            }
            if(good){
                found=1; found_n=n; break;
            }
        }
        if(found) break;
        blocks++;
        X = (t+1)*M - 1; // fully scanned up to X
        t++;
        now=time(NULL);
        if((int)(now-start) >= time_limit) break;
    }

    // output JSON
    printf("{\"k\":%d,\"M\":%llu,\"R\":%llu,\"nwheels\":%d,\"nrest\":%d,\"blocks_completed\":%d,\"X\":%llu,\"found\":%s",
           K, (unsigned long long)M, (unsigned long long)R, nwheel, nrest, blocks, X, found?"true":"false");
    if(found) printf(",\"found_n\":%llu", found_n);
    printf(",\"seconds\":%d}\n", (int)(time(NULL)-start));
    return 0;
}
