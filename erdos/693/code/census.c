/* Compute a(n)=max gap for Erdos #693 / OEIS A391118 for n in [start,end].
   Usage: census START END OUTFILE
   Single-threaded. Block-sieved. */
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

static long compute(int n){
    size_t size=(size_t)n*n;
    unsigned char *arr=calloc(size+1,1);
    if(!arr){ fprintf(stderr,"calloc fail n=%d\n",n); exit(1);}
    const size_t BS=262144;
    for(size_t base=n; base<=size; base+=BS){
        size_t hi=base+BS-1; if(hi>size) hi=size;
        for(int d=n+1; d<=2*n-1; d++){
            size_t first = (base + (size_t)d -1)/(size_t)d * (size_t)d;
            if(first < (size_t)d) first=d;
            if(first > hi) continue;
            for(size_t x=first; x<=hi; x+=(size_t)d) arr[x]=1;
        }
    }
    long maxgap=0, last=0; int found=0;
    for(size_t x=n; x<=size; x++){
        if(arr[x]){
            if(found){ long g=(long)x-last; if(g>maxgap) maxgap=g; }
            last=(long)x; found=1;
        }
    }
    free(arr);
    return maxgap;
}

int main(int argc,char**argv){
    if(argc<4){ fprintf(stderr,"usage: %s START END OUTFILE\n",argv[0]); return 1;}
    int start=atoi(argv[1]), end=atoi(argv[2]);
    FILE *f=fopen(argv[3],"a");
    if(!f){ perror("fopen"); return 1;}
    for(int n=start; n<=end; n++){
        clock_t t0=clock();
        long g=compute(n);
        double sec=(double)(clock()-t0)/CLOCKS_PER_SEC;
        fprintf(f,"%d %ld\n",n,g);
        fflush(f);
        fprintf(stderr,"n=%d maxgap=%ld time=%.3f\n",n,g,sec);
    }
    fclose(f);
    return 0;
}
