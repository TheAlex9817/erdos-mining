#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <omp.h>

static int t_global;
static int primes[64];
static int nprimes;

static void init_primes(int t) {
    t_global = t;
    // sieve primes < t
    char *is = calloc(t,1);
    for (int i=2;i<t;i++) is[i]=1;
    nprimes=0;
    for (int i=2;i<t;i++) {
        if (is[i]) {
            primes[nprimes++]=i;
            for (int j=i*i;j<t;j+=i) is[j]=0;
        }
    }
    free(is);
}

// compute Q_t
static uint64_t compute_Q(int t) {
    uint64_t Q=1;
    for (int pi=0; pi<nprimes; pi++) {
        int p=primes[pi];
        uint64_t pe=p;
        int e=1;
        while (pe < (uint64_t)t) { pe*=p; e++; }
        // multiply Q by p^e
        for (int k=0;k<e;k++) Q*=p;
    }
    return Q;
}

// segmented label computation for m in [lo, hi): L[i] = min(s_t(lo+i), t)
static void compute_labels(uint64_t lo, uint64_t hi, int *L) {
    size_t sz = (size_t)(hi-lo);
    for (size_t i=0;i<sz;i++) L[i]=1;
    for (int pi=0; pi<nprimes; pi++) {
        int p=primes[pi];
        uint64_t start = (lo + p - 1) / p * (uint64_t)p;
        for (uint64_t m=start; m<hi; m+=p) {
            size_t idx = (size_t)(m-lo);
            // divide out p factors
            uint64_t x=m;
            int pp=1;
            while (x % p == 0) { x/=p; pp*=p; if (pp >= t_global) break; }
            int cur = L[idx];
            // multiply capped
            long long prod = (long long)cur * pp;
            if (prod >= t_global) L[idx]=t_global;
            else L[idx]=(int)prod;
        }
    }
    // cap any that are >= t (already t) and ensure at least 1
    for (size_t i=0;i<sz;i++) {
        if (L[i] < 1) L[i]=1;
        if (L[i] >= t_global) L[i]=t_global;
    }
}

int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr,"usage: %s t [Nlim] [blocksize]\n", argv[0]); return 1; }
    int t = atoi(argv[1]);
    init_primes(t);
    uint64_t Q = compute_Q(t);
    uint64_t Nmax = Q;
    if (argc >= 3) {
        unsigned long long lim = strtoull(argv[2], NULL, 10);
        if (lim > 0 && lim < Nmax) Nmax = lim;
    }
    size_t B = (argc>=4)? (size_t)strtoull(argv[3],NULL,10) : (1<<20);
    if (B < (size_t)t+1) B = (size_t)t+1;

    int nthreads = 1;
    char *env = getenv("OMP_NUM_THREADS");
    if (env) nthreads = atoi(env);
    if (nthreads < 1) nthreads = 1;
    if (nthreads > 2) nthreads = 2;

    // per-thread results
    uint64_t best_val[2]; uint64_t best_n[2];
    for (int i=0;i<nthreads;i++){ best_val[i]=UINT64_MAX; best_n[i]=0; }

    #pragma omp parallel num_threads(nthreads)
    {
        int tid = omp_get_thread_num();
        uint64_t chunk = Nmax / nthreads;
        uint64_t rem = Nmax % nthreads;
        uint64_t ns = tid*chunk + (tid < (int)rem ? tid : rem);
        // Actually compute start properly:
        // start = sum of (chunk+1) for tid<rem else rem*(chunk+1)+(tid-rem)*chunk
        uint64_t s, e;
        if (tid < (int)rem) { s = (uint64_t)tid*(chunk+1); e = s + (chunk+1); }
        else { s = (uint64_t)rem*(chunk+1) + (uint64_t)(tid-rem)*chunk; e = s + chunk; }
        if (e > Nmax) e = Nmax;

        // freq array per thread
        int *freq = calloc(t+1, sizeof(int));
        int distinct=0, smallpos=0;
        #define ADD_LABEL(LAB) do { \
            if ((LAB) < t) { \
                if (freq[(LAB)]==0) distinct++; \
                freq[(LAB)]++; \
                smallpos++; \
            } \
        } while(0)
        #define REM_LABEL(LAB) do { \
            if ((LAB) < t) { \
                freq[(LAB)]--; \
                smallpos--; \
                if (freq[(LAB)]==0) distinct--; \
            } \
        } while(0)

        // block loop
        uint64_t ncur = s;
        // We'll process blocks
        size_t Lsz = B + (size_t)t; // enough
        int *L = malloc(Lsz * sizeof(int));
        while (ncur < e) {
            uint64_t nend = ncur + B;
            if (nend > e) nend = e;
            uint64_t lo = ncur + 1;
            uint64_t hi = nend + (uint64_t)t; // exclusive
            // ensure L size
            size_t need = (size_t)(hi-lo);
            if (need > Lsz) { Lsz = need; L = realloc(L, Lsz*sizeof(int)); }
            compute_labels(lo, hi, L);

            // initial window k=0 for n=ncur
            // reset
            memset(freq, 0, (t+1)*sizeof(int));
            distinct=0; smallpos=0;
            for (int i=0;i<t;i++) ADD_LABEL(L[i]);
            // update
            uint64_t f = (uint64_t)t - (uint64_t)smallpos + (uint64_t)distinct;
            if (f < best_val[tid] || (f==best_val[tid] && ncur < best_n[tid])) {
                best_val[tid]=f; best_n[tid]=ncur;
            }
            size_t blocklen = (size_t)(nend - ncur);
            for (size_t k=1;k<blocklen;k++) {
                REM_LABEL(L[k-1]);
                ADD_LABEL(L[k + (size_t)t - 1]);
                uint64_t n = ncur + k;
                f = (uint64_t)t - (uint64_t)smallpos + (uint64_t)distinct;
                if (f < best_val[tid] || (f==best_val[tid] && n < best_n[tid])) {
                    best_val[tid]=f; best_n[tid]=n;
                }
            }
            ncur = nend;
        }
        free(L);
        free(freq);
        #undef ADD_LABEL
        #undef REM_LABEL
    }

    // combine
    uint64_t gv = best_val[0], gn = best_n[0];
    for (int i=1;i<nthreads;i++) {
        if (best_val[i] < gv || (best_val[i]==gv && best_n[i] < gn)) {
            gv = best_val[i]; gn = best_n[i];
        }
    }
    printf("t=%d Q=%llu Nmax=%llu best_f=%llu best_n=%llu\n", t, (unsigned long long)Q, (unsigned long long)Nmax, (unsigned long long)gv, (unsigned long long)gn);
    return 0;
}
