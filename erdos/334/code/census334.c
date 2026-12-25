#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>
#include <immintrin.h>

typedef uint64_t u64;
static double now(void){struct timespec ts;clock_gettime(CLOCK_MONOTONIC,&ts);return ts.tv_sec+1e-9*ts.tv_nsec;}

typedef struct { u64 *a; size_t n, cap; } vec;
static void vpush(vec*v,u64 x){ if(v->n==v->cap){v->cap=v->cap?v->cap*2:1024; v->a=realloc(v->a,v->cap*sizeof(u64)); if(!v->a){fprintf(stderr,"OOM\n");exit(1);} } v->a[v->n++]=x; }
static int cmp_u64(const void*a,const void*b){u64 x=*(const u64*)a,y=*(const u64*)b;return x<y?-1:x>y;}

static void gen_rec(vec*v,u64 limit,const int*ps,int np,int idx,u64 cur){
    vpush(v,cur);
    for(int j=idx;j<np;j++){ u64 p=(u64)ps[j]; if(cur>limit/p) continue; gen_rec(v,limit,ps,np,j,cur*p); }
}
static void gen_list(vec*v,u64 limit,const int*ps,int np){
    v->a=NULL;v->n=0;v->cap=0; gen_rec(v,limit,ps,np,0,1); qsort(v->a,v->n,sizeof(u64),cmp_u64);
}

static vec L, M2;
// append y-smooth numbers v with A <= v < B to out (unsorted), using L (23-smooth) and M2 (primes>23)
static void gen_range(vec*out,u64 A,u64 B){
    if(B<=A){out->n=0;return;}
    out->n=0; size_t i=L.n; u64 Am1=A-1;
    for(size_t k=0;k<M2.n;k++){
        u64 m=M2.a[k]; if(m>=B) break;
        u64 thA=Am1/m; // keep L > thA  <=> L*m >= A
        while(i>0 && L.a[i-1]>thA) i--;
        u64 thB=(B-1)/m;
        for(size_t j=i;j<L.n && L.a[j]<=thB;j++) vpush(out,L.a[j]*m);
    }
    qsort(out->a,out->n,sizeof(u64),cmp_u64);
}
static inline int getbit(const u64*tbl,u64 x){ return (int)((tbl[x>>6]>>(x&63))&1ULL); }

static int is_smooth(u64 x,const int*odd,int no){
    for(int i=0;i<no;i++){ u64 p=(u64)odd[i]; while(x%p==0) x/=p; if(x==1) return 1; }
    return x==1;
}

// OR shifted pattern P (Pw words; P[-1]=0,P[Pw]=0 guards) into dst at word offset woff and bit shift r (0..63)
static inline void or_shift(u64*dst,const u64*P,size_t Pw,long woff,int r){
    u64*d=dst+woff;
    if(r==0){
        size_t k=0;
        for(;k+4<=Pw;k+=4){
            __m256i a=_mm256_loadu_si256((const __m256i*)(P+k));
            __m256i b=_mm256_loadu_si256((const __m256i*)(d+k));
            _mm256_storeu_si256((__m256i*)(d+k),_mm256_or_si256(a,b));
        }
        for(;k<Pw;k++) d[k]|=P[k];
    } else {
        __m128i cnt=_mm_cvtsi32_si128(r), cntr=_mm_cvtsi32_si128(64-r);
        size_t k=0;
        for(;k+4<=Pw;k+=4){
            __m256i cur=_mm256_loadu_si256((const __m256i*)(P+k));
            __m256i prev=_mm256_loadu_si256((const __m256i*)(P+k-1));
            __m256i x=_mm256_or_si256(_mm256_sll_epi64(cur,cnt),_mm256_srl_epi64(prev,cntr));
            __m256i y=_mm256_loadu_si256((const __m256i*)(d+k));
            _mm256_storeu_si256((__m256i*)(d+k),_mm256_or_si256(x,y));
        }
        for(;k<Pw;k++) d[k]|=(P[k]<<r)|(P[k-1]>>(64-r));
        d[Pw]|=P[Pw-1]>>(64-r);
    }
}

typedef struct { u64 n; } nonrep_t;
static nonrep_t nonreps[1024]; static int n_nonrep=0;

// exhaustive search over all y-smooth t <= n/2 for a representation n=s+t; return least t or 0
static const int *g_odd; static int g_no; static u64 g_n; static u64 g_best; static u64 g_visited;
static void exh_rec(u64 cur,int idx,const int*ps,int np,u64 lim){
    if(g_best && cur>=g_best) { return; }
    g_visited++;
    if((g_best==0 || cur<g_best) && is_smooth(g_n-cur,g_odd,g_no)) g_best=cur;
    for(int j=idx;j<np;j++){ u64 p=(u64)ps[j]; if(cur>lim/p) continue; u64 v=cur*p; if(g_best && v>=g_best) continue; exh_rec(v,j,ps,np,lim); }
}
static u64 exhaustive_least(u64 n,const int*allp,int np,const int*odd,int no,u64*visited){
    g_n=n; g_odd=odd; g_no=no; g_best=0; g_visited=0;
    exh_rec(1,0,allp,np,n/2);
    *visited=g_visited; return g_best;
}

int main(int argc,char**argv){
    if(argc<5){ fprintf(stderr,"usage: %s y A B maxX [Dbits=21] [TBLbits=25] [chunkbits=32] [progressfile] [resultfile]\n",argv[0]); return 1; }
    u64 y=strtoull(argv[1],0,10);
    u64 A=strtoull(argv[2],0,10);
    u64 B=strtoull(argv[3],0,10);
    u64 XMAX=strtoull(argv[4],0,10);
    int Dbits = argc>5?atoi(argv[5]):21;
    int TBLbits = argc>6?atoi(argv[6]):25;
    int chunkbits = argc>7?atoi(argv[7]):32;
    const char*progress = argc>8?argv[8]:"progress.log";
    const char*resfile = argc>9?argv[9]:"summary.txt";

    u64 BLOCK=1ULL<<24;
    u64 D=1ULL<<Dbits;
    u64 TBL=1ULL<<TBLbits;
    u64 EXH_LIM=1ULL<<28;
    u64 MARGIN=EXH_LIM; // S includes smooth s down to block start - MARGIN
    u64 CHUNK=1ULL<<chunkbits;

    // prime lists
    int allp[64]; int np=0;
    // generate primes up to y by trial division
    for(int x=2;(u64)x<=y;x++){
        int ok=1; for(int d=2;d*d<=x;d++) if(x%d==0){ok=0;break;}
        if(ok) allp[np++]=x;
    }
    int smallp[64],bigp[64],oddp[64]; int ns=0,nb=0,no=0;
    for(int i=0;i<np;i++){ if(allp[i]<=23) smallp[ns++]=allp[i]; else bigp[nb++]=allp[i]; if(allp[i]>2) oddp[no++]=allp[i]; }

    double t0=now();
    gen_list(&L,XMAX,smallp,ns);
    gen_list(&M2,XMAX,bigp,nb);
    fprintf(stderr,"[setup] y=%llu L=%zu M2=%zu build=%.2fs\n",(unsigned long long)y,L.n,M2.n,now()-t0);

    // smooth table for t < TBL
    u64 tw=(TBL+63)/64; u64*tbl=calloc(tw,sizeof(u64));
    if(!tbl){fprintf(stderr,"OOM tbl\n");return 1;}
    {
        vec tmp={0}; gen_range(&tmp,1,TBL);
        for(size_t i=0;i<tmp.n;i++){ u64 v=tmp.a[i]; tbl[v>>6]|=1ULL<<(v&63); }
        fprintf(stderr,"[setup] tbl smooth=%zu\n",tmp.n);
        free(tmp.a);
    }
    // patterns for t < D
    size_t Pw=(D/2)/64;
    u64*Pa=aligned_alloc(64,(Pw+8)*sizeof(u64));
    u64*Pb=aligned_alloc(64,(Pw+8)*sizeof(u64));
    memset(Pa,0,(Pw+8)*sizeof(u64)); memset(Pb,0,(Pw+8)*sizeof(u64));
    u64*po=Pa+1,*pe=Pb+1;
    {
        vec tmp={0}; gen_range(&tmp,1,D);
        for(size_t i=0;i<tmp.n;i++){
            u64 v=tmp.a[i]; if(v==0) continue;
            if((v&1)==0){ u64 u=v/2; if(u<D/2) pe[u>>6]|=1ULL<<(u&63); }
            else { u64 u=(v-1)/2; if(u<D/2) po[u>>6]|=1ULL<<(u&63); }
        }
        fprintf(stderr,"[setup] D smooth=%zu\n",tmp.n);
        free(tmp.a);
    }

    size_t Bbits=BLOCK/2, Bwords=Bbits/64;
    // guarded destination: need guard >= Pw+2 words both sides
    size_t total=2*Pw+32+Bwords;
    u64*mem=aligned_alloc(64,total*sizeof(u64));
    if(!mem){fprintf(stderr,"OOM mem\n");return 1;}
    u64*dst=mem+Pw+8;

    FILE*pr=fopen(progress,"w"); if(pr){fprintf(pr,"# census y=%llu A=%llu B=%llu maxX=%llu D=2^%d TBL=2^%d chunk=2^%d\n",(unsigned long long)y,(unsigned long long)A,(unsigned long long)B,(unsigned long long)XMAX,Dbits,TBLbits,chunkbits);fflush(pr);}

    u64 blockStart=(A/BLOCK)*BLOCK;
    u64 chunkStart=(A/CHUNK)*CHUNK;
    // ensure chunkStart aligned and <= blockStart
    u64 cumU=0,cumH=0,cumWalk=0,cumFallback=0,cumExh=0,cumBlocks=0;
    u64 globalMaxT=0, globalMaxArg=0;
    u64 processed_up_to=A; // everything in [A,processed_up_to) verified representable
    double tstart=now();

    for(u64 cs=chunkStart; cs<B; cs+=CHUNK){
        u64 ce = cs+CHUNK; if(ce>B) ce=B;
        // generate S for smooth s in [cs - MARGIN, ce)
        vec S={0};
        u64 lo = (cs>MARGIN)? cs-MARGIN : 1;
        gen_range(&S, lo, ce);
        size_t sp=0; // pointer for walk, monotone across chunk (all H n increasing)
        // blocks in this chunk intersecting [A,B)
        u64 b0 = (cs<blockStart)? blockStart : cs;
        // cs is multiple of CHUNK which is multiple of BLOCK; blockStart maybe <cs for first? if A<CHUNK etc; take max
        if(b0 < cs) b0=cs;
        for(u64 base=b0; base<ce; base+=BLOCK){
            u64 bend=base+BLOCK; if(bend>ce) bend=ce;
            // process block [base,bend) intersect [A,B)
            if(bend<=A) continue;
            // zero central bitmap (full BLOCK words)
            memset(dst,0,Bwords*sizeof(u64));
            // bit pass: iterate smooth s in (base-D, base+BLOCK) (use S; S covers lo<=... <=ce)
            // lower bound index for s >= base-D+1
            u64 loVal = (base>=D)? (base-D+1) : 1;
            // find first idx via binary search in S
            size_t li=0,hi=S.n;
            while(li<hi){ size_t mid=(li+hi)/2; if(S.a[mid]<loVal) li=mid+1; else hi=mid; }
            size_t si=li;
            u64 sHi = base+BLOCK; // s < base+BLOCK
            size_t shifts=0;
            for(;si<S.n && S.a[si]<sHi;si++){
                u64 s=S.a[si];
                long o=(long)(s-(long)base);
                long off; u64*P;
                if((o&1)==0){ P=po; off=o/2; } else { P=pe; off=(o-1)/2; }
                long rr=off%64; if(rr<0) rr+=64;
                long qq=(off-rr)/64;
                or_shift(dst,P,Pw,qq,(int)rr);
                shifts++;
            }
            // scan uncovered bits
            u64 bu=0,bh=0,bw=0,bf=0,be=0;
            u64 bmaxT=0,bmaxArg=0;
            for(size_t w=0;w<Bwords;w++){
                u64 miss=~dst[w];
                while(miss){
                    int bit=__builtin_ctzll(miss); miss&=miss-1;
                    size_t i=(w<<6)+bit; if(i>=Bbits) continue;
                    u64 n=base+2*(u64)i+1;
                    if(n<A || n>=B || n>=bend) continue;
                    bu++;
                    int has=0;
                    for(int j=0;j<no;j++){ if(n%(u64)oddp[j]==0){has=1;break;} }
                    if(has) continue;
                    bh++;
                    u64 sMax=n-D;
                    while(sp<S.n && S.a[sp]<=sMax) sp++;
                    ssize_t j=(ssize_t)sp-1;
                    int found=0; u64 tmin=0;
                    u64 sMinT = (n>=TBL)? n-TBL : 0;
                    // table range t < TBL
                    for(; j>=0 && S.a[j]>=sMinT; j--){
                        bw++;
                        u64 t=n-S.a[j];
                        if(getbit(tbl,t)){ found=1; tmin=t; break; }
                    }
                    if(!found){
                        u64 sMin28 = (n>=EXH_LIM)? n-EXH_LIM : 0;
                        for(; j>=0 && S.a[j]>=sMin28; j--){
                            bw++;
                            u64 t=n-S.a[j];
                            if(is_smooth(t,oddp,no)){ found=1; tmin=t; break; }
                        }
                    }
                    if(!found){
                        bf++; // fallback to exhaustive
                        u64 vis=0;
                        u64 t=exhaustive_least(n,allp,np,oddp,no,&vis);
                        cumExh+=vis;
                        if(t){ found=1; tmin=t; }
                        else {
                            if(n_nonrep<1024) nonreps[n_nonrep++].n=n;
                            fprintf(stderr,"[NONREP] n=%llu\n",(unsigned long long)n);
                        }
                    }
                    if(found){ if(tmin>bmaxT){bmaxT=tmin;bmaxArg=n;} if(tmin>globalMaxT){globalMaxT=tmin;globalMaxArg=n;} }
                    be++;
                }
            }
            cumU+=bu; cumH+=bh; cumWalk+=bw; cumFallback+=bf; cumBlocks++;
            if(be>0) processed_up_to=(bend<B?bend:B); // mark progress conservatively if any H processed? Actually entire block processed
            else processed_up_to=(bend<B?bend:B);
            // update processed_up_to only after full block processed
            if(bend>=B) processed_up_to=B;
            (void)shifts;
        }
        double el=now()-tstart;
        fprintf(stderr,"[chunk] up_to=%llu U=%llu H=%llu walk=%llu fallback=%llu exh=%llu nonrep=%d blocks=%llu elapsed=%.1fs\n",
            (unsigned long long)processed_up_to,(unsigned long long)cumU,(unsigned long long)cumH,(unsigned long long)cumWalk,(unsigned long long)cumFallback,(unsigned long long)cumExh,n_nonrep,(unsigned long long)cumBlocks,el);
        if(pr){fprintf(pr,"%llu U=%llu H=%llu walk=%llu fallback=%llu exh=%llu nonrep=%d blocks=%llu elapsed=%.1fs maxT=%llu maxTarg=%llu\n",
            (unsigned long long)processed_up_to,(unsigned long long)cumU,(unsigned long long)cumH,(unsigned long long)cumWalk,(unsigned long long)cumFallback,(unsigned long long)cumExh,n_nonrep,(unsigned long long)cumBlocks,el,(unsigned long long)globalMaxT,(unsigned long long)globalMaxArg); fflush(pr);}
        free(S.a);
    }
    // write result summary
    FILE*rf=fopen(resfile,"w");
    if(rf){
        fprintf(rf,"census_result y=%llu A=%llu B=%llu maxX=%llu Dbits=%d TBLbits=%d chunkbits=%d\n",(unsigned long long)y,(unsigned long long)A,(unsigned long long)B,(unsigned long long)XMAX,Dbits,TBLbits,chunkbits);
        fprintf(rf,"blocks=%llu U=%llu H=%llu walk=%llu fallback=%llu exhaustive_visited=%llu nonrep_count=%d\n",
            (unsigned long long)cumBlocks,(unsigned long long)cumU,(unsigned long long)cumH,(unsigned long long)cumWalk,(unsigned long long)cumFallback,(unsigned long long)cumExh,n_nonrep);
        fprintf(rf,"processed_up_to=%llu elapsed=%.2fs max_t_min=%llu max_t_arg=%llu\n",(unsigned long long)processed_up_to,now()-tstart,(unsigned long long)globalMaxT,(unsigned long long)globalMaxArg);
        for(int i=0;i<n_nonrep;i++) fprintf(rf,"nonrep %llu\n",(unsigned long long)nonreps[i].n);
        fclose(rf);
    }
    if(pr)fclose(pr);
    printf("DONE up_to=%llu nonrep=%d elapsed=%.2fs\n",(unsigned long long)processed_up_to,n_nonrep,now()-tstart);
    return n_nonrep?2:0;
}
