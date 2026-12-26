#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

static void die(const char*m){fprintf(stderr,"ERROR: %s\n",m);exit(1);}

int main(int argc,char**argv){
    long M=60000000, N=10000000;
    const char *gpath=NULL;
    for(int i=1;i<argc;i++){
        if(!strcmp(argv[i],"--M")) M=atol(argv[++i]);
        else if(!strcmp(argv[i],"--N")) N=atol(argv[++i]);
        else if(!strcmp(argv[i],"--gpath")) gpath=argv[++i];
        else {fprintf(stderr,"unknown %s\n",argv[i]);return 2;}
    }
    if(!gpath) die("need --gpath");
    /* read g binary */
    FILE *fg=fopen(gpath,"rb");
    if(!fg) die("open gpath");
    /* size check */
    fseek(fg,0,SEEK_END); long sz=ftell(fg); fseek(fg,0,SEEK_SET);
    if(sz!=(N+1)*2){ fprintf(stderr,"size %ld expected %ld\n",sz,(N+1)*2); return 1; }
    uint16_t *gfile=malloc((size_t)(N+1)*2);
    if(!gfile) die("alloc gfile");
    if(fread(gfile,2,N+1,fg)!=(size_t)N+1) die("read gfile");
    fclose(fg);

    /* linear sieve */
    char *comp=calloc((size_t)M+1,1);
    uint32_t *phi=malloc((size_t)(M+1)*4);
    if(!comp||!phi) die("alloc");
    phi[0]=0; phi[1]=1;
    long pc=0;
    long primes_cap=M/10+1000;
    uint32_t *primes=malloc((size_t)primes_cap*4);
    if(!primes) die("alloc primes");
    for(long i=2;i<=M;i++){
        if(!comp[i]){
            primes[pc++]=i;
            phi[i]= (uint32_t)(i-1);
        }
        for(long j=0;j<pc;j++){
            uint32_t p=primes[j];
            long ip=(long)i*p;
            if(ip>M) break;
            comp[ip]=1;
            if(i % p ==0){ phi[ip]=phi[i]*p; break; }
            else phi[ip]=phi[i]*(p-1);
        }
    }
    /* count */
    uint32_t *g2=calloc((size_t)N+1,4);
    if(!g2) die("alloc g2");
    for(long m=1;m<=M;m++){
        uint32_t n=phi[m];
        if(n<=(uint32_t)N) g2[n]++;
    }
    /* compare */
    long mism=0;
    for(long n=0;n<=N;n++){
        if(g2[n]!=(uint32_t)gfile[n]){
            mism++;
            if(mism<=10) fprintf(stderr,"mismatch n=%ld file=%u recomputed=%u\n",n,gfile[n],g2[n]);
        }
    }
    fprintf(stderr,"mismatches=%ld\n",mism);
    /* argmax */
    long argmax=0; uint32_t maxv=0;
    for(long n=0;n<=N;n++) if(g2[n]>maxv){maxv=g2[n];argmax=n;}
    fprintf(stderr,"argmax=%ld value=%u\n",argmax,maxv);

    free(g2); free(phi); free(comp); free(primes); free(gfile);
    return mism==0 ? 0 : 1;
}
