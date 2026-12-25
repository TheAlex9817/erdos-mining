#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

/* Compute largest prime factor (LPF) for every n in [0,B].
   LPF[0]=0, LPF[1]=1. Output binary file of int32. */
int main(int argc, char** argv){
    if(argc<3){ fprintf(stderr,"usage: %s B outfile\n",argv[0]); return 1; }
    long B = atol(argv[1]);
    const char* out = argv[2];
    size_t n = B+1;
    int *lpf = calloc(n, sizeof(int));
    if(!lpf){ fprintf(stderr,"oom\n"); return 1; }
    lpf[1]=1;
    /* sieve: for each prime p, set lpf[m]=p for multiples */
    /* Use char sieve for primes */
    char *iscomp = calloc(n,1);
    if(!iscomp){ fprintf(stderr,"oom2\n"); return 1; }
    for(long p=2; p<=B; p++){
        if(iscomp[p]) continue;
        /* p prime */
        for(long m=p; m<=B; m+=p){
            iscomp[m]=1;
            lpf[m]= (int)p; /* increasing p => last largest */
        }
        /* mark composites for p: start p*p */
        if(p*p<=B){
            for(long m=p*p; m<=B; m+=p) iscomp[m]=1;
        }
    }
    /* Note: primes themselves have lpf set to themselves in first loop? For prime p, loop m=p sets lpf[p]=p. Good. Composites get overwritten by larger primes. */
    FILE* f=fopen(out,"wb");
    if(!f){ fprintf(stderr,"open fail\n"); return 1; }
    fwrite(lpf, sizeof(int), n, f);
    fclose(f);
    fprintf(stderr,"done B=%ld\n",B);
    free(lpf); free(iscomp);
    return 0;
}
