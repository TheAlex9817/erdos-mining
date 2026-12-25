#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>
static struct timespec g_t0;
static long long g_next=1000000;
static inline double elapsed(){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return (t.tv_sec-g_t0.tv_sec)+(t.tv_nsec-g_t0.tv_nsec)/1e9;}
typedef unsigned __int128 u128;
static const int OGR[14] = {0,0,1,3,6,11,17,25,34,44,55,72,85,106};
static int D, M;
static int Bcur[16], Ccur[16];
static long long testedB = 0;
static long long cNodes = 0;
static int foundFlag = 0;
static int foundB[16], foundC[16];

static inline int pc128(u128 x){return __builtin_popcountll((uint64_t)x)+__builtin_popcountll((uint64_t)(x>>64));}
static inline int ctz128(u128 x){uint64_t lo=(uint64_t)x; return lo?__builtin_ctzll(lo):64+__builtin_ctzll((uint64_t)(x>>64));}
static inline int highest_bit(u128 x){
    uint64_t hi=(uint64_t)(x>>64);
    if(hi) return 127-__builtin_clzll(hi);
    uint64_t lo=(uint64_t)x;
    return lo?63-__builtin_clzll(lo):-1;
}
static inline u128 rngmask(int lo,int hi){
    if(lo>hi) return 0;
    int len=hi-lo+1;
    u128 m = len>=128 ? ~(u128)0 : ((((u128)1)<<len)-1);
    return m<<lo;
}

static int search_C(int depth, u128 used, u128 Cmask, u128 avail, int spanB){
    cNodes++;
    if(depth==D){
        if(Ccur[D-1] < spanB) return 0;
        // canonical reflection for C (optional): c1 <= last gap
        if(Ccur[1] > Ccur[D-1]-Ccur[D-2]) return 0;
        memcpy(foundB,Bcur,sizeof(Bcur));
        memcpy(foundC,Ccur,sizeof(Ccur));
        return 1;
    }
    int need = D - depth;
    if(pc128(avail) < need) return 0;
    if(highest_bit(avail) < spanB) return 0;
    if(highest_bit(avail) - Ccur[depth-1] < OGR[need+1]) return 0;
    { int sp=M-Ccur[depth-1]; int free=sp - pc128(used & rngmask(1,sp)); if(free < need*(need+1)/2) return 0; }
    int hi = M - OGR[D-depth];
    u128 it = avail;
    while(it){
        int v = ctz128(it);
        if(v > hi) break;
        it &= it-1;
        if(depth==D-1 && v < spanB) continue;
        u128 Dnew=0;
        for(int j=0;j<depth;j++) Dnew |= ((u128)1) << (v - Ccur[j]);
        u128 nused = used | Dnew;
        u128 nC = Cmask | (((u128)1) << v);
        u128 nav = avail & rngmask(v+1,M);
        u128 forbid = nused << v;
        for(int j=0;j<depth;j++) forbid |= (nused << Ccur[j]);
        nav &= ~forbid;
        Ccur[depth] = v;
        if(search_C(depth+1, nused, nC, nav, spanB)) return 1;
    }
    return 0;
}

static void dfs_B(int depth, u128 used, u128 Bmask, u128 avail){
    if(foundFlag) return;
    if(depth==D){
        // reflection canonical: b1 <= last gap
        if(Bcur[1] > Bcur[D-1] - Bcur[D-2]) return;
        testedB++;
        if(testedB>=g_next){ fprintf(stderr,"[progress] testedB=%lld cNodes=%lld time=%.1fs\n",testedB,cNodes,elapsed()); g_next += 1000000; }
        // initialize C search
        Ccur[0]=0;
        u128 availC = (~used) & rngmask(1,M);
        // Actually need only values <= M; and difference c1 must not be in used, which this does.
        if(search_C(1, used, (u128)1, availC, Bcur[D-1])){
            foundFlag=1;
        }
        return;
    }
    int need = D - depth;
    if(pc128(avail) < need) return;
    int hi = M - OGR[D-depth];
    u128 it = avail;
    while(it){
        int v = ctz128(it);
        if(v > hi) break;
        it &= it-1;
        u128 Dnew=0;
        for(int j=0;j<depth;j++) Dnew |= ((u128)1) << (v - Bcur[j]);
        u128 nused = used | Dnew;
        u128 nB = Bmask | (((u128)1) << v);
        u128 nav = avail & rngmask(v+1,M);
        u128 forbid = nused << v;
        for(int j=0;j<depth;j++) forbid |= (nused << Bcur[j]);
        nav &= ~forbid;
        Bcur[depth]=v;
        dfs_B(depth+1, nused, nB, nav);
        if(foundFlag) return;
    }
}

int main(int argc,char**argv){
    if(argc<3){fprintf(stderr,"usage: %s D M\n",argv[0]);return 2;}
    D=atoi(argv[1]); M=atoi(argv[2]);
    struct timespec t0,t1;
    clock_gettime(CLOCK_MONOTONIC,&t0); g_t0=t0;
    Bcur[0]=0;
    u128 availB = rngmask(1,M);
    dfs_B(1, 0, (u128)1, availB);
    clock_gettime(CLOCK_MONOTONIC,&t1);
    double dt=(t1.tv_sec-t0.tv_sec)+(t1.tv_nsec-t0.tv_nsec)/1e9;
    if(foundFlag){
        printf("D=%d M=%d SAT testedB=%lld cNodes=%lld time=%.3fs B=[",D,M,testedB,cNodes,dt);
        for(int i=0;i<D;i++) printf("%s%d",i?",":"",foundB[i]);
        printf("] C=[");
        for(int i=0;i<D;i++) printf("%s%d",i?",":"",foundC[i]);
        printf("]\n");
    } else {
        printf("D=%d M=%d UNSAT testedB=%lld cNodes=%lld time=%.3fs\n",D,M,testedB,cNodes,dt);
    }
    return 0;
}
