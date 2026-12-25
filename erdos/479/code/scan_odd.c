/* Scan odd n in [LO,HI] for strict negative-k solutions 2^n = k mod n,
 * n > |k|, where k belongs to a supplied target list (negative k values). */
#include <errno.h>
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned __int128 u128;
static const int B=20000;
static inline uint64_t powmod2(uint64_t n){
    int hb=63-__builtin_clzll(n);
    uint64_t r=1;
    for(int i=hb;i>=0;i--){
        r=(uint64_t)(((u128)r*r)%n);
        if((n>>i)&1) r=(uint64_t)(((u128)r<<1)%n);
    }
    return r;
}
static int parse_u64(const char*s,uint64_t*out){
    if(!s||!*s) return 0;
    for(const char*p=s;*p;p++) if(*p<'0'||*p>'9') return 0;
    errno=0; char*end=0; unsigned long long v=strtoull(s,&end,10);
    if(errno==ERANGE||!end||*end) return 0; *out=(uint64_t)v; return 1;
}
int main(int argc,char**argv){
    if(argc<5){fprintf(stderr,"usage: %s LO HI parts part_index targets_file\n",argv[0]);return 2;}
    uint64_t lo,hi,parts,pidx;
    if(!parse_u64(argv[1],&lo)||!parse_u64(argv[2],&hi)||!parse_u64(argv[3],&parts)||!parse_u64(argv[4],&pidx)){fprintf(stderr,"bad args\n");return 2;}
    if(parts<1||pidx>=parts){fprintf(stderr,"bad split\n");return 2;}
    uint8_t tgt[B+1]; memset(tgt,0,sizeof(tgt));
    FILE*f=fopen(argv[5],"r");
    if(!f){perror("targets");return 2;}
    char line[256]; int nt=0;
    while(fgets(line,sizeof(line),f)){
        if(line[0]=='#'||line[0]=='\n') continue;
        long k=strtol(line,NULL,10); long m=labs(k);
        if(m>=1&&m<=B){ if(!tgt[m]) nt++; tgt[m]=1; }
    }
    fclose(f);
    if(nt==0){fprintf(stderr,"no targets\n");return 2;}
    if(lo<2) lo=2;
    if((lo&1)==0) lo++;
    uint64_t count=0; uint64_t *found=calloc(B+1,sizeof(uint64_t));
    if(!found){fprintf(stderr,"oom\n");return 1;}
    for(uint64_t n=lo;n<=hi;n+=2){
        if(n%parts!=pidx) continue;
        uint64_t r=powmod2(n); count++;
        if(r>0 && n>r){
            uint64_t m=n-r;
            if(m<=B && tgt[m] && found[m]==0){ found[m]=n; printf("%d %" PRIu64 "\n",-m,n); fflush(stdout); }
        }
        if(hi-n<2) break;
    }
    fprintf(stderr,"done range [%" PRIu64 ",%" PRIu64 "] part %" PRIu64 "/%" PRIu64 " odd_n=%" PRIu64 "\n",lo,hi,pidx,parts,count);
    for(int m=1;m<=B;m++) if(found[m]) printf("%d %" PRIu64 "\n",-m,found[m]);
    return 0;
}
