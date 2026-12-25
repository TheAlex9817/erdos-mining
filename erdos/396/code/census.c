/*
 * Erdős Problem #396 / OEIS A375077 census.
 * Counts E_k(N) = #{n <= N : n(n-1)...(n-k) divides C(2n,n)} for k=0..8.
 *
 * Method: segmented sieve over terms. For a prime p and term m divisible by p^e,
 * write m = p*q. For p > 2K (K=8) the block length is < p/2, so
 * v_p(C(2(m+i),m+i)) = v_p(C(2q,q)) = carries_p(q) for every 0 <= i <= K,
 * independent of i. A failure caps Kmax(m+i) at i-1.
 * Small primes p <= 2K are handled directly against precomputed digit-carry tables.
 * Residual primes > sqrt(hi) are prime with exponent 1; supply >= 1 iff 2*(m/p) >= p.
 *
 * Usage: ./census N K
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <time.h>

typedef unsigned long long u64;
typedef long long i64;

static int K = 8;
static const int SEG_START = 1000;

// prime list up to limit
static int *primes;
static int nprimes;
static void make_primes(int limit) {
    char *s = calloc(limit+1,1);
    for (int i=2;i*i<=limit;i++) if(!s[i]) for(int j=i*i;j<=limit;j+=i) s[j]=1;
    int c=0; for(int i=2;i<=limit;i++) if(!s[i]) c++;
    primes = malloc(sizeof(int)*c); nprimes=0;
    for(int i=2;i<=limit;i++) if(!s[i]) primes[nprimes++]=i;
    free(s);
}

static inline int carries_full(u64 n, u64 p) {
    int cnt=0, carry=0;
    while (n) {
        u64 d = n % p; n /= p;
        int t = (int)(2*d) + carry;
        if (t >= (int)p) { cnt++; carry=1; } else carry=0;
    }
    return cnt;
}
static inline int carry_ge1(u64 q, u64 p) {
    while (q) {
        u64 d = q % p; q /= p;
        if (2*d >= p) return 1;
    }
    return 0;
}
static inline int vp(u64 m, int p) {
    int e=0; while (m % p == 0) { m /= p; e++; }
    return e;
}

// small-prime carry tables
#define NSMALL_MAX 16
typedef struct {
    int p;
    uint32_t B;
    uint8_t *cnt0,*out0,*cnt1,*out1;
} STable;
static STable stab[NSMALL_MAX];
static int nsmall;
static int small_ps[NSMALL_MAX];

static void build_stable(STable *t, int p, uint32_t B) {
    t->p=p; t->B=B;
    t->cnt0=calloc(B,1); t->out0=calloc(B,1); t->cnt1=calloc(B,1); t->out1=calloc(B,1);
    int m=0; uint32_t BB=1; while(BB < B){ BB *= (uint32_t)p; m++; }
    for (uint32_t x=0; x<B; x++) {
        for (int cin=0; cin<=1; cin++) {
            uint32_t y=x; int carry=cin, cnt=0;
            for (int pos=0; pos<m; pos++) {
                int d = (int)(y % (uint32_t)p); y /= (uint32_t)p;
                int total = 2*d + carry;
                if (total >= p) { cnt++; carry=1; } else carry=0;
            }
            if (cin==0) { t->cnt0[x]=(uint8_t)cnt; t->out0[x]=(uint8_t)carry; }
            else { t->cnt1[x]=(uint8_t)cnt; t->out1[x]=(uint8_t)carry; }
        }
    }
}
static inline int supply_small(u64 n, int idx) {
    if (stab[idx].p == 2) return __builtin_popcountll(n);
    uint32_t B = stab[idx].B;
    uint32_t lo = (uint32_t)(n % B);
    uint32_t hi = (uint32_t)(n / B);
    int c = stab[idx].out0[lo];
    int cnt = stab[idx].cnt0[lo];
    cnt += c ? stab[idx].cnt1[hi] : stab[idx].cnt0[hi];
    return cnt;
}

int main(int argc, char **argv) {
    u64 N = argc>1 ? strtoull(argv[1],0,10) : 10000000ULL;
    if (argc>2) K = atoi(argv[2]);
    fprintf(stderr,"N=%llu K=%d\n",N,K);
    int sq = (int)sqrt((double)N) + 2; if (sq < SEG_START+10) sq = SEG_START+10;
    make_primes(sq+10);

    // small primes <=2K
    nsmall=0;
    for (int i=0;i<nprimes && primes[i]<=2*K;i++) {
        int p=primes[i]; small_ps[nsmall]=p;
        uint32_t B=1; while (B <= (uint32_t)(sqrt((double)N)+10)) B*=p;
        // ensure B > sqrt(N) also B maybe >? and also B <= some limit
        build_stable(&stab[nsmall], p, B);
        nsmall++;
    }
    fprintf(stderr,"nsmall=%d:",nsmall);
    for(int j=0;j<nsmall;j++) fprintf(stderr," %d(B=%u)",stab[j].p, stab[j].B);
    fprintf(stderr,"\n");

    // direct counts for n < SEG_START? we'll start segments from 1 but handle lo<1000 separately using direct exact check
    u64 counts[64]; memset(counts,0,sizeof(counts));
    u64 first_wit[64]; for(int k=0;k<64;k++) first_wit[k]=0;
    u64 first_nongov[64]; for(int k=0;k<64;k++) first_nongov[k]=0;
    int8_t hist_isE0[64]; memset(hist_isE0,0,sizeof(hist_isE0));
    u64 next_pow10 = 10;

    // direct method for n from 1..min(SEG_START-1,N)
    u64 direct_end = (N < SEG_START-1) ? N : SEG_START-1;
    for (u64 n=1;n<=direct_end;n++) {
        int kmax=-1;
        for (int k=0;k<=K;k++) {
            if (n <= (u64)k) break;
            // check product n-k..n divides C(2n,n) prime by prime
            int ok=1;
            // factor all terms using prime list up to sqrt(n)
            // for each term factor via primes
            // gather demand in small local arrays
            // simpler: loop primes up to n dividing block
            for (int pi=0; pi<nprimes && (u64)primes[pi]<=n && ok; pi++) {
                int p=primes[pi];
                int dem=0;
                for (int i=0;i<=k;i++) {
                    u64 m=n-i; while (m%(u64)p==0){dem++; m/=(u64)p;}
                }
                if (dem) {
                    int sup=carries_full(n,p);
                    if (dem>sup) ok=0;
                }
            }
            if (!ok) break;
            kmax=k;
        }
        for(int k=0;k<=kmax && k<(int)(sizeof(counts)/sizeof(counts[0]));k++) {
            counts[k]++;
            if (!first_wit[k]) first_wit[k]=n;
        }
        if (kmax>=0) {
            // non-governor: some term n-i not in E0. E0 check for term m
            // compute E0 for n..n-kmax (only small n)
            for(int k=0;k<=kmax;k++) {
                if (first_nongov[k]) continue;
                int allgov=1;
                for(int i=0;i<=k && allgov;i++) {
                    u64 m=n-i;
                    // check m | C(2m,m)
                    int gov=1;
                    for (int pi=0; pi<nprimes && (u64)primes[pi]<=m; pi++) {
                        int p=primes[pi]; int e=0; u64 temp=m;
                        while(temp%(u64)p==0){e++;temp/=(u64)p;}
                        if (!e) continue;
                        if (e > carries_full(m,p)) {gov=0;break;}
                    }
                    if (!gov) allgov=0;
                }
                if (!allgov) first_nongov[k]=n;
            }
        }
        if (n == next_pow10) {
            printf("CHECK %llu", (unsigned long long)n);
            for(int k=0;k<=K;k++) printf(" %llu",(unsigned long long)counts[k]);
            printf("\n");
            next_pow10 *= 10;
        }
    }
    fprintf(stderr,"direct done up to %llu\n",direct_end);

    if (N >= SEG_START) {
        // initialize history with E0 status for n = SEG_START-K .. SEG_START-1
        for (int i=0;i<K;i++) {
            u64 n0 = (u64)SEG_START - K + (u64)i;
            int gov=1;
            for (int pi=0; pi<nprimes && (u64)primes[pi]*(u64)primes[pi]<=n0; pi++) {
                int p=primes[pi]; u64 temp=n0; int e=0;
                while (temp%(u64)p==0){e++; temp/=(u64)p;}
                if (e && carries_full(n0,(u64)p) < e) { gov=0; break; }
            }
            if (gov) {
                // residual >1 had exponent 1 and p>sqrt(n0); check via actual factor temp? handle simply factor fully using primes up to n0
                u64 temp=n0; gov=1;
                for (int pi=0; pi<nprimes && (u64)primes[pi]<=temp; pi++) {
                    int p=primes[pi]; int e=0;
                    while (temp%(u64)p==0){e++; temp/=(u64)p;}
                    if (e && carries_full(n0,(u64)p) < e) { gov=0; break; }
                }
            }
            hist_isE0[i]=(int8_t)gov;
        }
        int S = 1<<20; // segment size
        u64 lo = SEG_START;
        while (lo <= N) {
            u64 hi = lo + S - 1; if (hi > N) hi = N;
            int seg = (int)(hi - lo + 1);
            u64 ext_lo = lo - K;
            int T = seg + K;
            u64 *rem = malloc(sizeof(u64)*T);
            for (int j=0;j<T;j++) rem[j] = ext_lo + (u64)j;
            int8_t *cap = malloc(seg);
            memset(cap, K, seg);
            uint64_t *big_ends = malloc(sizeof(uint64_t)*T);

            // process primes <= sqrt(hi)
            int sql = (int)sqrt((double)hi) + 1;
            int lim_pi = 0; while(lim_pi<nprimes && primes[lim_pi] <= sql) lim_pi++;
            for (int pi=0; pi<lim_pi; pi++) {
                int p = primes[pi];
                u64 firstm = (ext_lo + p - 1)/(u64)p * (u64)p;
                for (u64 m=firstm; m<=hi; m+=(u64)p) {
                    int idx = (int)(m - ext_lo);
                    int e=0; u64 tmp=rem[idx];
                    while (tmp % (u64)p == 0) { tmp /= (u64)p; e++; }
                    rem[idx]=tmp;
                    u64 q = m / (u64)p;
                    int supply;
                    if (p <= 2*K) {
                        // find small idx
                        int si=-1; for(int z=0;z<nsmall;z++) if(stab[z].p==p){si=z;break;}
                        supply = supply_small(q, si);
                    } else if (e==1) {
                        supply = carry_ge1(q, (u64)p);
                    } else {
                        supply = carries_full(q, (u64)p);
                    }
                    if (e > supply) {
                        if (p > 2*K) {
                            // update caps for n=m+i i=0..K
                            int i0 = (m < lo) ? (int)(lo - m) : 0;
                            int i1 = (m + K > hi) ? (int)(hi - m) : K;
                            if (i1>K) i1=K;
                            if (i1<0) continue;
                            for (int i=i0;i<=i1;i++) {
                                int nidx = (int)(m + (u64)i - lo);
                                int nc = i - 1;
                                if (nc < cap[nidx]) cap[nidx]=(int8_t)nc;
                            }
                        } else {
                            // for i=0 only mark cap[m]
                            if (m>=lo && m<=hi) {
                                int nidx=(int)(m-lo);
                                if (cap[nidx] >= 0) cap[nidx]=-1;
                            }
                        }
                    }
                }
            }
            // residual large primes > sqrt(hi)
            u64 maxlower = 0;
            for (int j=0;j<T;j++) if (rem[j]>1) {
                u64 m = ext_lo + (u64)j;
                u64 p = rem[j];
                u64 q = m / p;
                int supply = (2*q >= p) ? 1 : 0;
                if (1 > supply) { // 2q < p
                    int i0 = (m < lo) ? (int)(lo - m) : 0;
                    int i1 = (m + K > hi) ? (int)(hi - m) : K;
                    if (i1>K) i1=K;
                    if (i1<0) continue;
                    for (int i=i0;i<=i1;i++) {
                        int nidx=(int)(m+(u64)i-lo);
                        int nc=i-1;
                        if (nc < cap[nidx]) cap[nidx]=(int8_t)nc;
                    }
                }
            }
            // Now small prime corrections & cap finalize
            int8_t *isE0 = malloc(seg);
            for (int idx=0; idx<seg; idx++) {
                int capv = cap[idx];
                u64 n = lo + (u64)idx;
                if (capv < 0) { isE0[idx]=0; continue; }
                int supplies[NSMALL_MAX], demands[NSMALL_MAX];
                int failk = -1;
                // k=0 check small primes
                for (int z=0; z<nsmall; z++) {
                    int p=stab[z].p;
                    supplies[z] = supply_small(n, z);
                    u64 m=n; int d=0; while(m%(u64)p==0){d++;m/=(u64)p;}
                    demands[z]=d;
                    if (d > supplies[z]) { failk=0; break; }
                }
                if (failk==0) { cap[idx]=-1; isE0[idx]=0; continue; }
                // k >= 1
                for (int k=1;k<=capv;k++) {
                    u64 m=n-(u64)k;
                    int fail=0;
                    for (int z=0; z<nsmall; z++) {
                        int p=stab[z].p;
                        u64 t=m; while(t%(u64)p==0){demands[z]++;t/=(u64)p;}
                        if (demands[z] > supplies[z]) { fail=1; break; }
                    }
                    if (fail) { capv = k-1; break; }
                }
                cap[idx]=(int8_t)capv;
                isE0[idx] = (capv>=0)?1:0;
            }
            // carry last K E0 flags across segment
            for (int idx=0; idx<seg; idx++) {
                int kmax=cap[idx];
                u64 n=lo+(u64)idx;
                if (kmax >= 0) {
                    for (int k=0;k<=kmax;k++) {
                        counts[k]++;
                        if (!first_wit[k]) first_wit[k]=n;
                    }
                    int need=0;
                    for(int k=0;k<=kmax;k++) if(!first_nongov[k]) {need=1;break;}
                    if (need) {
                        for(int k=0;k<=kmax;k++) {
                            if (first_nongov[k]) continue;
                            int allgov=1;
                            for(int i=0;i<=k;i++) {
                                int gov;
                                if (idx-i >= 0) gov = isE0[idx-i];
                                else gov = hist_isE0[K + (idx-i)];
                                if(!gov) {allgov=0;break;}
                            }
                            if(!allgov) first_nongov[k]=n;
                        }
                    }
                }
                if (n == next_pow10) {
                    printf("CHECK %llu", (unsigned long long)n);
                    for(int k=0;k<=K;k++) printf(" %llu",(unsigned long long)counts[k]);
                    printf("\n");
                    next_pow10 *= 10;
                }
            }
            // save last K isE0 of segment as history for next segment
            for (int i=0;i<K;i++) {
                int idx = seg - K + i;
                hist_isE0[i] = (idx>=0) ? isE0[idx] : 0;
            }
            free(rem); free(cap); free(isE0); free(big_ends);
            lo = hi+1;
        }
    }
    printf("counts:");
    for(int k=0;k<=K;k++) printf(" E%d=%llu", k, counts[k]);
    printf("\n");
    printf("first_wit:");
    for(int k=0;k<=K;k++) printf(" a%d=%llu", k, first_wit[k]);
    printf("\n");
    printf("first_nongov:");
    for(int k=0;k<=K;k++) printf(" ng%d=%llu", k, first_nongov[k]);
    printf("\n");
    return 0;
}
