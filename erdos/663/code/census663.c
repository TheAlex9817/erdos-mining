#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef unsigned __int128 u128;
typedef unsigned long long u64;

static int is_prime(u64 x){ if(x<2) return 0; if(x%2==0) return x==2; for(u64 i=3;i*i<=x;i+=2) if(x%i==0) return 0; return 1; }

static u64 modinv_u64(u64 a, u64 m){
    /* extended euclid */
    __int128 t=0, newt=1;
    u64 r=m, newr=a%m;
    while(newr!=0){
        u64 q=r/newr;
        __int128 tmp=t - (__int128)q*newt;
        t=newt; newt=tmp;
        u64 tr=r - q*newr;
        r=newr; newr=tr;
    }
    if(r>1) return 0; /* not invertible */
    if(t<0) t+=m;
    return (u64)t;
}

static void print_u128(u128 x){
    if(x==0){ putchar('0'); return; }
    char buf[64]; int n=0;
    while(x>0){ buf[n++]='0'+(int)(x%10); x/=10; }
    for(int i=n-1;i>=0;i--) putchar(buf[i]);
}

int main(int argc, char**argv){
    if(argc<2){ fprintf(stderr,"usage: %s Q\n", argv[0]); return 1; }
    u64 Q=atoll(argv[1]);
    // primes
    // collect primes p with 7 <= p < Q
    // first count
    int maxp=Q;
    // simple sieve
    char *comp=calloc(maxp+1,1);
    for(u64 i=2;i*i<=maxp;i++) if(!comp[i]) for(u64 j=i*i;j<=maxp;j+=i) comp[j]=1;
    // store primes
    int pc=0;
    for(u64 p=2;p<Q;p++) if(!comp[p] && p>=7) pc++;
    u64 *primes=malloc(pc*sizeof(u64));
    int idx=0;
    for(u64 p=2;p<Q;p++) if(!comp[p] && p>=7) primes[idx++]=p;
    free(comp);
    int m=pc;
    int s=m/2;
    int m1=s;
    int m2=m-s;
    // P_A, P_B
    u64 PA=1, PB=1;
    for(int i=0;i<m1;i++) PA*=primes[i];
    for(int i=m1;i<m;i++) PB*=primes[i];
    // idempotents for B
    u64 *EB=malloc(m2*sizeof(u64));
    for(int j=0;j<m2;j++){
        u64 p=primes[m1+j];
        u64 a=PB/p;
        u64 inv=modinv_u64(a%p, p);
        EB[j]=(a*inv)%PB; // may overflow? a up to 1e18, inv < p; product up to 1e18*80 ~ 8e19 > 2^64? Use __int128
    }
    // recompute EB safely
    for(int j=0;j<m2;j++){
        u64 p=primes[m1+j];
        u64 a=PB/p;
        u64 inv=modinv_u64(a%p, p);
        EB[j]=(u64)((__int128)a*inv % PB);
    }
    u64 invA=modinv_u64(PA % PB, PB);
    // enumerate B
    size_t total_B=1;
    for(int i=0;i<m2;i++) total_B*=6;
    u64 *arr=malloc(total_B*sizeof(u64));
    // digits
    unsigned char *dig=calloc(m2,1);
    u64 r=0;
    for(int j=0;j<m2;j++) r=(r + PB - EB[j])%PB; // -1 each
    for(size_t n=0;n<total_B;n++){
        u64 u=(u64)((__int128)r*invA % PB);
        arr[n]=u;
        // increment
        int pos=m2-1;
        while(pos>=0 && dig[pos]==5){
            r=(r + 5ULL*EB[pos])%PB; // careful 5*EB may overflow 64? EB<PB~1e18, 5* =5e18 < 9e18 okay for 64? 5e18 < 1.8e19 yes
            dig[pos]=0;
            pos--;
        }
        if(pos<0) break;
        r=(r + PB - EB[pos])%PB;
        dig[pos]++;
    }
    // radix sort arr (64-bit) in place
    u64 *tmp=malloc(total_B*sizeof(u64));
    for(int pass=0;pass<8;pass++){
        int shift=pass*8;
        size_t cnt[256]={0};
        for(size_t i=0;i<total_B;i++) cnt[(arr[i]>>shift)&0xFF]++;
        size_t pos[256]; pos[0]=0;
        for(int i=1;i<256;i++) pos[i]=pos[i-1]+cnt[i-1];
        for(size_t i=0;i<total_B;i++){
            unsigned char b=(arr[i]>>shift)&0xFF;
            tmp[pos[b]++]=arr[i];
        }
        // swap
        u64 *sw=arr; arr=tmp; tmp=sw;
    }
    // after 8 passes arr sorted (if even number passes; 8 even so arr points to original? Let's check: pass loop swaps each pass. Starting arr original. After 1 pass arr=tmp(original data moved to tmp), tmp=original. After 2 passes arr=original. After 8 (even) arr=original? Wait swap each pass: pass1 arr=tmp1; pass2 arr=orig; ... pass8 arr=orig. So arr points to original buffer. Good. But if total_B? fine.)
    // Actually after loop arr may be tmp if odd; 8 even -> original. We'll just use arr.

    // enumerate A
    unsigned char *digA=calloc(m1,1);
    u64 rA=0;
    for(int j=0;j<m1;j++){
        u64 p=primes[j];
        u64 a=PA/p;
        u64 inv=modinv_u64(a%p,p);
        u64 E=(u64)((__int128)a*inv % PA);
        // store E? recompute not needed; we need EA. Let's precompute EA array.
    }
    u64 *EA=malloc(m1*sizeof(u64));
    for(int j=0;j<m1;j++){
        u64 p=primes[j];
        u64 a=PA/p;
        u64 inv=modinv_u64(a%p,p);
        EA[j]=(u64)((__int128)a*inv % PA);
    }
    for(int j=0;j<m1;j++) rA=(rA + PA - EA[j])%PA;

    u128 best_n=0; int have=0;
    u64 best_rA=0, best_uB=0;
    size_t total_A=1;
    for(int i=0;i<m1;i++) total_A*=6;
    for(size_t n=0;n<total_A;n++){
        u64 uA=(u64)((__int128)rA*invA % PB);
        // bisect_left in arr for uA
        size_t lo=0, hi=total_B;
        while(lo<hi){
            size_t mid=(lo+hi)/2;
            if(arr[mid]<uA) lo=mid+1; else hi=mid;
        }
        size_t i=lo;
        if(i==total_B) i=0;
        u64 uB=arr[i];
        u64 t=(uB>=uA)? (uB-uA) : (PB - (uA-uB)); // (uB-uA)%PB
        // t = (uB - uA) mod PB
        t=(u64)(( (__int128)uB - (__int128)uA + PB) % PB); // since difference may be negative; add PB once enough? If difference < -PB? uB,uA in [0,PB), difference in (-PB,PB), so +PB enough.
        u128 nn=(u128)rA + (u128)PA*(u128)t;
        if(nn==0) nn=(u128)PA*(u128)PB;
        if(!have || nn<best_n){
            best_n=nn; have=1; best_rA=rA; best_uB=uB;
        }
        // increment A
        int pos=m1-1;
        while(pos>=0 && digA[pos]==5){
            rA=(rA + 5ULL*EA[pos])%PA;
            digA[pos]=0;
            pos--;
        }
        if(pos<0) break;
        rA=(rA + PA - EA[pos])%PA;
        digA[pos]++;
    }
    // output
    printf("Q=%llu m=%d split=%d/%d M=", (unsigned long long)Q, m, m1, m2);
    print_u128(best_n);
    printf("\n");
    // also print best_rA, best_uB
    printf("best_rA=%llu best_uB=%llu PA=%llu PB=%llu\n", (unsigned long long)best_rA, (unsigned long long)best_uB, (unsigned long long)PA, (unsigned long long)PB);
    // q(M,6)
    // convert best_n to decimal string? We'll just compute q by checking primes up to Q+200
    // Need M mod p for small primes. M = best_n. Compute q: least prime not dividing any of M+1..M+6.
    // We can compute M mod p using best_n mod p (best_n fits in 128; mod p).
    u64 Mmod; // not enough for M, but mod p can be computed from u128
    // We'll check primes
    // generate primes up to Q+200
    u64 limit=Q+200;
    char *comp2=calloc(limit+1,1);
    for(u64 i=2;i*i<=limit;i++) if(!comp2[i]) for(u64 j=i*i;j<=limit;j+=i) comp2[j]=1;
    u64 qM=0;
    for(u64 p=2;p<=limit;p++){
        if(comp2[p]) continue;
        int divides=0;
        for(int i=1;i<=6;i++){
            // (M+i) mod p
            u64 mi = (u64)(best_n % p); // best_n is u128; % p works
            if((mi + i) % p == 0){ divides=1; break; }
        }
        if(!divides){ qM=p; break; }
    }
    free(comp2);
    printf("q(M,6)=%llu\n", (unsigned long long)qM);
    u64 qPrev=0;
    // q(M-1) with fresh sieve
    char *comp3=calloc(limit+1,1);
    for(u64 i=2;i*i<=limit;i++) if(!comp3[i]) for(u64 j=i*i;j<=limit;j+=i) comp3[j]=1;
    for(u64 p=2;p<=limit;p++){
        if(comp3[p]) continue;
        int divides=0;
        for(int i=1;i<=6;i++){
            // (M-1+i) mod p = (M+i-1) mod p
            u64 mi=(u64)(best_n % p);
            if((mi + i - 1) % p == 0){ divides=1; break; } // M-1+i = M + (i-1)
        }
        if(!divides){ qPrev=p; break; }
    }
    free(comp3);
    printf("q(M-1,6)=%llu\n", (unsigned long long)qPrev);
    return 0;
}
