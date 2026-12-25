#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
// Exhaustive brute force for A401834 / g_3(n): max |A|, A subset [n],
// every m has at most 2 representations m=a*b with a<b in A.
// Uses forbidden 6-sets = union of 3 distinct factor pairs of same m.
typedef struct { uint32_t mask; } Clause;
int main(int argc, char** argv){
    int lo = atoi(argv[1]), hi = atoi(argv[2]);
    for(int n=lo; n<=hi; n++){
        int maxm = n*n;
        // pairs per product
        typedef struct { int a,b; } Pair;
        Pair *pairs = malloc(sizeof(Pair)*(size_t)(n*(n-1)/2));
        int *cnt = calloc((size_t)maxm+1, sizeof(int));
        int np=0;
        for(int a=1;a<=n;a++) for(int b=a+1;b<=n;b++){
            int m=a*b; pairs[np].a=a; pairs[np].b=b; cnt[m]++; np++;
        }
        // build index lists per m
        int *start = malloc(sizeof(int)*(maxm+2));
        int tot=0;
        for(int m=0;m<=maxm;m++){ start[m]=tot; tot+=cnt[m]; }
        start[maxm+1]=tot;
        int *pos = malloc(sizeof(int)*(maxm+1));
        memcpy(pos,start,sizeof(int)*(maxm+1));
        int *idx = malloc(sizeof(int)*tot);
        for(int i=0;i<np;i++){ int m=pairs[i].a*pairs[i].b; idx[pos[m]++]=i; }
        // enumerate clauses (unique 6-masks up to n<=22 fits 32-bit)
        uint32_t *cl = malloc(sizeof(uint32_t)*1000000);
        int nc=0;
        for(int m=0;m<=maxm;m++){
            int s=start[m], e=start[m+1];
            int r=e-s;
            if(r<3) continue;
            for(int i=0;i<r;i++){
                int pi=idx[s+i];
                uint32_t mi = (1u<<(pairs[pi].a-1)) | (1u<<(pairs[pi].b-1));
                for(int j=i+1;j<r;j++){
                    int pj=idx[s+j];
                    uint32_t mij = mi | (1u<<(pairs[pj].a-1)) | (1u<<(pairs[pj].b-1));
                    for(int k=j+1;k<r;k++){
                        int pk=idx[s+k];
                        uint32_t f = mij | (1u<<(pairs[pk].a-1)) | (1u<<(pairs[pk].b-1));
                        cl[nc++]=f;
                    }
                }
            }
        }
        // deduplicate clauses (optional, improves speed)
        // simple insertion sort? use hash table
        int table = 1; while(table < nc*2) table <<= 1;
        uint32_t *ht = calloc((size_t)table, sizeof(uint32_t));
        int nu=0;
        for(int i=0;i<nc;i++){
            uint32_t f=cl[i];
            uint32_t h=(f*2654435761u) & (table-1);
            while(ht[h] && ht[h]!=f) h=(h+1)&(table-1);
            if(!ht[h]){ ht[h]=f; cl[nu++]=f; }
        }
        nc=nu;
        free(ht);
        // brute force all subsets
        uint32_t total = (n==32)?0xffffffffu:((1u<<n)-1);
        int best=-1; uint32_t bestmask=0;
        for(uint32_t mask=0; mask<=total; mask++){
            int ok=1;
            for(int i=0;i<nc;i++){ uint32_t f=cl[i]; if((mask & f)==f){ ok=0; break; } }
            if(ok){ int pc=__builtin_popcount(mask); if(pc>best){ best=pc; bestmask=mask; } }
        }
        printf("{\"n\":%d,\"a\":%d,\"witness\":[", n, best);
        int first=1;
        for(int i=0;i<n;i++) if(bestmask & (1u<<i)){ if(!first) printf(","); printf("%d", i+1); first=0; }
        printf("],\"clauses\":%d}\n", nc);
        free(pairs); free(cnt); free(start); free(pos); free(idx); free(cl);
    }
    return 0;
}
