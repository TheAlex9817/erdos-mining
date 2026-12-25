#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
int main(int argc,char**argv){
    uint64_t T=strtoull(argv[1],0,10), W=strtoull(argv[2],0,10);
    const char*path=argv[3];
    uint64_t N=T+W;
    uint32_t *spf=malloc((size_t)(N+1)*4);
    for(uint64_t i=0;i<=N;i++) spf[i]=(uint32_t)i;
    for(uint64_t i=2;i*i<=N;i++) if(spf[i]==i)
        for(uint64_t j=i*i;j<=N;j+=i) if(spf[j]==j) spf[j]=(uint32_t)i;
    size_t maxbits=(size_t)(20*N+1000); uint8_t *seen=calloc(maxbits/8+16,1);
    uint8_t *vals=malloc(W);
    uint64_t sum=0,zeros=0,maxa=0,maxn=0;
    uint32_t *divs=malloc(8192*4);
    for(uint64_t n=2;n<=N;n++){
        uint64_t x=n; size_t nd=1; divs[0]=1;
        while(x>1){ uint32_t p=spf[x]; int e=0; uint64_t pp=1;
            while(x%p==0){x/=p;e++;}
            size_t old=nd;
            for(int k=1;k<=e;k++){ pp*=p; for(size_t j=0;j<old;j++) divs[nd++]=(uint32_t)(divs[j]*pp); }
        }
        // insertion sort
        for(size_t i=1;i<nd;i++){uint32_t v=divs[i];size_t j=i;while(j>0&&divs[j-1]>v){divs[j]=divs[j-1];j--;}divs[j]=v;}
        uint64_t s=0; uint32_t deb=0;
        for(size_t j=1;j<nd;j++){ s+=divs[j]; if(s>=maxbits){fprintf(stderr,"maxbits overflow n=%llu s=%llu\n",(unsigned long long)n,(unsigned long long)s);return 2;}
            if(!(seen[s>>3]&(1u<<(s&7)))){ seen[s>>3]|=(1u<<(s&7)); deb++; } }
        if(n>T){ vals[n-T-1]=(uint8_t)deb; sum+=deb; if(!deb)zeros++; if(deb>maxa){maxa=deb;maxn=n;} }
    }
    printf("BRUTE T=%llu W=%llu sum=%llu zeros=%llu max=%llu at %llu\n",(unsigned long long)T,(unsigned long long)W,(unsigned long long)sum,(unsigned long long)zeros,(unsigned long long)maxa,(unsigned long long)maxn);
    FILE*fp=fopen(path,"rb"); if(!fp){perror("open");return 3;}
    uint8_t *ref=malloc(W); if(fread(ref,1,W,fp)!=W){fprintf(stderr,"short read\n");return 4;} fclose(fp);
    if(memcmp(ref,vals,W)==0){printf("MATCH\n");return 0;}
    size_t d=0; for(size_t i=0;i<W;i++) if(ref[i]!=vals[i]){ if(d<10) printf("diff n=%llu ref=%u brute=%u\n",(unsigned long long)(T+1+i),ref[i],vals[i]); d++; }
    printf("MISMATCH %zu\n",d); return 1;
}
