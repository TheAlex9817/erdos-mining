#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

static int N;
static unsigned char *is_prime;
static unsigned char *a;

static int maxE;
static int pow2[64];

static int found_k;

/* check k distinct powers via recursion; returns 1 if found */
static int search(int n, int k, int start, int idx, int sum) {
    if (idx == k) {
        int rem = n - sum;
        if (rem >= 2 && is_prime[rem]) return 1;
        return 0;
    }
    /* choose remaining exponents */
    int remaining = k - idx;
    for (int e = start; e <= maxE; e++) {
        int p = pow2[e];
        if (sum + p > n - 2) break; /* remainder at least 2 */
        /* ensure enough room for remaining-1 more distinct larger powers? minimal next sum */
        if (search(n, k, e+1, idx+1, sum + p)) return 1;
    }
    return 0;
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr,"usage: %s N outpath\n", argv[0]); return 1; }
    N = atoi(argv[1]);
    /* sieve */
    is_prime = calloc(N+1, 1);
    for (int i=2;i<=N;i++) is_prime[i]=1;
    for (int i=2;(long long)i*i<=N;i++) if (is_prime[i]) for (int j=i*i;j<=N;j+=i) is_prime[j]=0;

    a = calloc(N+1, 1);
    for (int i=0;i<=N;i++) a[i]=255;

    maxE=0;
    while ((1<<(maxE+1)) <= N) maxE++;
    for (int e=0;e<=maxE;e++) pow2[e]=1<<e;

    for (int n=2;n<=N;n++) {
        if (is_prime[n]) { a[n]=0; continue; }
        int done=0;
        for (int k=1;k<=10 && !done;k++) {
            if (search(n,k,0,0,0)) { a[n]=k; done=1; }
        }
        if (!done) a[n]=254; /* unresolved */
    }

    FILE *f=fopen(argv[2],"wb");
    if (!f){perror("fopen");return 1;}
    /* write n a(n) lines for n=2..N */
    for (int n=2;n<=N;n++) fprintf(f,"%d %d\n", n, a[n]);
    fclose(f);
    /* summary to stderr */
    long long counts[12]={0};
    int maxk=0; int maxn=0;
    for (int n=2;n<=N;n++){ if(a[n]<12) counts[a[n]]++; if(a[n]>maxk && a[n]<250){maxk=a[n];maxn=n;} }
    /* actually max over all */
    maxk=0; maxn=0;
    for (int n=2;n<=N;n++){ if(a[n]<250 && a[n]>maxk){maxk=a[n];maxn=n;} }
    fprintf(stderr,"N=%d maxk=%d at n=%d\n", N, maxk, maxn);
    for (int k=0;k<=10;k++) fprintf(stderr,"count k=%d: %lld\n", k, counts[k]);
    long long unres=0; for(int n=2;n<=N;n++) if(a[n]>=250) unres++; fprintf(stderr,"unresolved=%lld\n",unres);
    return 0;
}
