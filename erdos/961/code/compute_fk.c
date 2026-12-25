#include <stdio.h>
#include <stdlib.h>
#include <time.h>

int main(int argc, char** argv){
    if(argc<4){ fprintf(stderr,"usage: %s B lpf.bin kmin kmax [outcsv]\n",argv[0]); return 1; }
    long B=atol(argv[1]);
    const char* bin=argv[2];
    int kmin=atoi(argv[3]);
    int kmax=atoi(argv[4]);
    const char* out = argc>5? argv[5] : NULL;
    FILE* f=fopen(bin,"rb");
    if(!f){ fprintf(stderr,"open bin fail\n"); return 1; }
    size_t n=B+1;
    int *lpf=malloc(n*sizeof(int));
    if(fread(lpf,sizeof(int),n,f)!=n){ fprintf(stderr,"read fail\n"); return 1; }
    fclose(f);
    FILE* of = out? fopen(out,"w") : stdout;
    fprintf(of,"k,f(k),maxrun_start,maxrun_len_searched_to\n");
    for(int k=kmin; k<=kmax; k++){
        long best=0, beststart=0;
        long cur=0, curstart=0;
        /* scan m from k+1 to B */
        for(long m=k+1; m<=B; m++){
            if(lpf[m] <= k && lpf[m]!=0){
                if(cur==0) curstart=m;
                cur++;
            } else {
                if(cur>best){ best=cur; beststart=curstart; }
                cur=0;
            }
        }
        if(cur>best){ best=cur; beststart=curstart; }
        /* f(k)=best+1 */
        fprintf(of,"%d,%ld,%ld,%ld\n", k, best+1, beststart, best);
    }
    if(out) fclose(of);
    fprintf(stderr,"done\n");
    free(lpf);
    return 0;
}
