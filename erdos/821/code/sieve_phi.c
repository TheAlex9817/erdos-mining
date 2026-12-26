#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>

static void die(const char *m){ fprintf(stderr,"ERROR: %s\n",m); exit(1); }

int main(int argc, char**argv){
    long M = 60000000;
    long N = 10000000;
    const char *gout = NULL;
    const char *records = NULL;
    const char *summary = NULL;
    for(int i=1;i<argc;i++){
        if(!strcmp(argv[i],"--M")) M=atol(argv[++i]);
        else if(!strcmp(argv[i],"--N")) N=atol(argv[++i]);
        else if(!strcmp(argv[i],"--gout")) gout=argv[++i];
        else if(!strcmp(argv[i],"--records")) records=argv[++i];
        else if(!strcmp(argv[i],"--summary")) summary=argv[++i];
        else { fprintf(stderr,"unknown arg %s\n",argv[i]); return 2; }
    }
    if(M<2 || N<1) die("bad M/N");
    fprintf(stderr,"M=%ld N=%ld\n",M,N);

    /* phi array uint32 */
    uint32_t *phi = calloc((size_t)M+1, sizeof(uint32_t));
    if(!phi) die("alloc phi");
    for(long i=0;i<=M;i++) phi[i]=(uint32_t)i;

    clock_t t0=clock();
    /* classic totient sieve */
    for(long p=2;p<=M;p++){
        if(phi[p]==(uint32_t)p){ /* prime */
            for(long j=p;j<=M;j+=p){
                phi[j] -= phi[j]/(uint32_t)p;
            }
        }
    }
    double t1=(double)(clock()-t0)/CLOCKS_PER_SEC;
    fprintf(stderr,"sieve done in %.2f s\n",t1);

    /* count g */
    uint32_t *g = calloc((size_t)N+1, sizeof(uint32_t));
    if(!g) die("alloc g");
    long maxm_small = 0;
    long nonzero=0;
    for(long m=1;m<=M;m++){
        uint32_t n = phi[m];
        if(n <= (uint32_t)N){
            g[n]++;
            if(m > maxm_small) maxm_small = m;
        }
    }
    for(long n=0;n<=N;n++) if(g[n]>0) nonzero++;
    fprintf(stderr,"maxm with phi<=N: %ld\n", maxm_small);

    /* argmax */
    long argmax=0; uint32_t maxval=0;
    for(long n=0;n<=N;n++){
        if(g[n]>maxval){ maxval=g[n]; argmax=n; }
    }
    fprintf(stderr,"argmax=%ld value=%u\n",argmax,maxval);

    /* records (running max over n increasing) */
    FILE *fr=NULL;
    if(records){ fr=fopen(records,"w"); if(!fr) die("open records"); }
    uint32_t cur=0;
    long nrec=0;
    for(long n=0;n<=N;n++){
        if(g[n]>cur){
            cur=g[n];
            if(fr) fprintf(fr,"%ld %u\n",n,g[n]);
            nrec++;
        }
    }
    if(fr) fclose(fr);
    fprintf(stderr,"records=%ld\n",nrec);

    /* write g binary uint16 */
    if(gout){
        FILE *fg=fopen(gout,"wb");
        if(!fg) die("open gout");
        /* ensure values fit uint16 */
        for(long n=0;n<=N;n++) if(g[n]>65535){ fprintf(stderr,"overflow at %ld\n",n); die("value>65535"); }
        for(long n=0;n<=N;n++){
            uint16_t v=(uint16_t)g[n];
            fwrite(&v,2,1,fg);
        }
        fclose(fg);
    }

    /* summary */
    if(summary){
        FILE *fs=fopen(summary,"w");
        if(!fs) die("open summary");
        fprintf(fs,"{\"M\":%ld,\"N\":%ld,\"maxm_with_phi_le_N\":%ld,\"argmax_n\":%ld,\"argmax_value\":%u,\"records\":%ld,\"nonzero_n\":%ld,\"g1\":%u}\n",
            M,N,maxm_small,argmax,maxval,nrec,nonzero,g[1]);
        fclose(fs);
    }

    free(g); free(phi);
    return 0;
}
