/*
 * Erdős Problem #468 — exact interval extension of the debut census a(n).
 *
 * Computes exact a(n) = |D_n \ union_{m<n} D_m| (OEIS A387502) for every
 * n in (T, T+W] by a single increasing scan m = 2..T against a bounded
 * membership structure, then processing the interval in order.
 *
 * Memory is bounded independently of T's full sum range:
 *   - a dense bitmap for values 0..X (X chosen by caller, e.g. 6e9 -> 750 MB)
 *   - a hash set for the (few) interval target values > X
 *   - fixed-size per-window buffers.
 * For T = 4e9, X = 6e9 the peak RSS stays under 1 GiB.
 *
 * Exactness:
 *   Lemma 1 (LCM compression): only cuts d >= Q(n) can debut, where
 *   Q(n) = max p^a over p^a || n.  Skipping d < Q(n) is safe because the
 *   value equals a prefix sum of L = lcm(E) < n, which is scanned earlier.
 *   Lemma 2 (two-sweep): sweeps over a window emit the divisor prefix sums
 *   in increasing divisor order without storing divisor lists.
 *   Lemma 3: processing the interval in increasing n with the global union
 *   marks each debut exactly once.
 *
 * Usage: extend468 T W X OUTDIR [CHECK]
 *   CHECK=1 enables published checkpoint checks at 10^6..10^9 (requires X > max sigma).
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>

#define SLAB_SHIFT 23
#define SLAB_VALS  (1u << SLAB_SHIFT)
#define SLAB_MASK  (SLAB_VALS - 1u)
#define WIN        (1 << 18)

static inline uint64_t mix64(uint64_t x) {
    x += 0x9e3779b97f4a7c15ULL;
    x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL;
    x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL;
    return x ^ (x >> 31);
}

/* ---------------- simple SHA-256 for a(n) stream ---------------- */
typedef struct { uint32_t h[8]; uint64_t len_bits; uint8_t buf[64]; size_t idx; } Sha;
static const uint32_t K256[64] = {
0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,
0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,
0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2};
static inline uint32_t rr(uint32_t x,int n){return (x>>n)|(x<<(32-n));}
static void sha_init(Sha*s){s->h[0]=0x6a09e667;s->h[1]=0xbb67ae85;s->h[2]=0x3c6ef372;s->h[3]=0xa54ff53a;s->h[4]=0x510e527f;s->h[5]=0x9b05688c;s->h[6]=0x1f83d9ab;s->h[7]=0x5be0cd19;s->len_bits=0;s->idx=0;}
static void sha_block(Sha*s,const uint8_t*b){uint32_t w[64];for(int i=0;i<16;i++)w[i]=((uint32_t)b[4*i]<<24)|((uint32_t)b[4*i+1]<<16)|((uint32_t)b[4*i+2]<<8)|b[4*i+3];
for(int i=16;i<64;i++){uint32_t s0=rr(w[i-15],7)^rr(w[i-15],18)^(w[i-15]>>3);uint32_t s1=rr(w[i-2],17)^rr(w[i-2],19)^(w[i-2]>>10);w[i]=w[i-16]+s0+w[i-7]+s1;}
uint32_t a=s->h[0],bb=s->h[1],c=s->h[2],d=s->h[3],e=s->h[4],f=s->h[5],g=s->h[6],h=s->h[7];
for(int i=0;i<64;i++){uint32_t S1=rr(e,6)^rr(e,11)^rr(e,25);uint32_t ch=(e&f)^((~e)&g);uint32_t t1=h+S1+ch+K256[i]+w[i];uint32_t S0=rr(a,2)^rr(a,13)^rr(a,22);uint32_t maj=(a&bb)^(a&c)^(bb&c);uint32_t t2=S0+maj;h=g;g=f;f=e;e=d+t1;d=c;c=bb;bb=a;a=t1+t2;}
s->h[0]+=a;s->h[1]+=bb;s->h[2]+=c;s->h[3]+=d;s->h[4]+=e;s->h[5]+=f;s->h[6]+=g;s->h[7]+=h;}
static void sha_update(Sha*s,const uint8_t*d,size_t n){s->len_bits+=(uint64_t)n*8;while(n){size_t t=64-s->idx;if(t>n)t=n;memcpy(s->buf+s->idx,d,t);s->idx+=t;d+=t;n-=t;if(s->idx==64){sha_block(s,s->buf);s->idx=0;}}}
static void sha_final_hex(Sha*s,char*out){uint64_t bits=s->len_bits;uint8_t pad=0x80;sha_update(s,&pad,1);uint8_t z=0;while(s->idx!=56)sha_update(s,&z,1);uint8_t L[8];for(int i=0;i<8;i++)L[7-i]=(uint8_t)(bits>>(8*i));sha_update(s,L,8);for(int i=0;i<8;i++)sprintf(out+8*i,"%08x",s->h[i]);out[64]=0;}

/* ---------------- interval target hash (> X) ---------------- */
/*
 * Keys are > X >= 2^23 and < 2^35, so bit 63 is a free "seen" flag.
 */
typedef struct {
    uint64_t *key;
    size_t cap, mask, count;
} HashSet;

static void hs_init(HashSet *h, size_t expected) {
    size_t cap = 16;
    while (cap < expected * 2) cap <<= 1;
    h->key = (uint64_t *)calloc(cap, sizeof(uint64_t));
    if (!h->key) { fprintf(stderr, "hs alloc fail %zu\n", cap); exit(1); }
    h->cap = cap; h->mask = cap - 1; h->count = 0;
}
static void hs_free(HashSet *h) { free(h->key); h->key=NULL; h->cap=h->count=0; }

static size_t hs_slot(const HashSet *h, uint64_t v) {
    size_t s = (size_t)mix64(v) & h->mask;
    while (h->key[s] && (h->key[s] & ~(1ULL << 63)) != v)
        s = (s + 1) & h->mask;
    return s;
}
static void hs_insert(HashSet *h, uint64_t v) {
    if ((h->count + 1) * 10 > h->cap * 7) {
        /* grow */
        size_t ncap = h->cap << 1;
        uint64_t *nk = (uint64_t *)calloc(ncap, sizeof(uint64_t));
        if (!nk) { fprintf(stderr, "hs grow fail\n"); exit(1); }
        size_t nmask = ncap - 1;
        for (size_t i = 0; i < h->cap; i++) if (h->key[i]) {
            uint64_t k = h->key[i] & ~(1ULL << 63);
            size_t s = (size_t)mix64(k) & nmask;
            while (nk[s]) s = (s + 1) & nmask;
            nk[s] = h->key[i];
        }
        free(h->key); h->key = nk; h->cap = ncap; h->mask = nmask;
    }
    size_t s = hs_slot(h, v);
    if (!h->key[s]) { h->key[s] = v; h->count++; }
    /* if already present, keep existing seen bit (mark seen only in scan) */
}
static inline uint64_t *hs_find(HashSet *h, uint64_t v) {
    size_t s = (size_t)mix64(v) & h->mask;
    for (;;) {
        uint64_t k = h->key[s];
        if (!k) return NULL;
        if ((k & ~(1ULL << 63)) == v) return &h->key[s];
        s = (s + 1) & h->mask;
    }
}

/* ---------------- primes up to limit ---------------- */
static uint32_t *make_primes(uint64_t lim, size_t *np) {
    uint8_t *c = (uint8_t *)calloc((size_t)lim + 1, 1);
    if (!c) { fprintf(stderr, "sieve alloc fail lim=%llu\n", (unsigned long long)lim); exit(1); }
    for (uint64_t i = 2; i * i <= lim; i++)
        if (!c[i]) for (uint64_t j = i * i; j <= lim; j += i) c[j] = 1;
    size_t n = 0;
    for (uint64_t i = 2; i <= lim; i++) if (!c[i]) n++;
    uint32_t *p = (uint32_t *)malloc(n * sizeof(uint32_t));
    if (!p) { fprintf(stderr, "primes alloc fail\n"); exit(1); }
    size_t k = 0;
    for (uint64_t i = 2; i <= lim; i++) if (!c[i]) p[k++] = (uint32_t)i;
    free(c); *np = n; return p;
}

/* ---------------- segmented factorization helpers ---------------- */
typedef struct {
    uint32_t *fac;   /* chunk * 10 */
    uint8_t  *ex;    /* chunk * 10 */
    uint8_t  *nf;    /* chunk */
} FacStore;

static void facstore_alloc(FacStore *f, size_t chunk) {
    f->fac = (uint32_t *)malloc(chunk * 10 * 4);
    f->ex  = (uint8_t  *)malloc(chunk * 10);
    f->nf  = (uint8_t  *)malloc(chunk);
    if (!f->fac || !f->ex || !f->nf) { fprintf(stderr, "facstore alloc fail\n"); exit(1); }
}
static void facstore_free(FacStore *f) { free(f->fac); free(f->ex); free(f->nf); }

/* Factor [u,v] into fs (indices 0..v-u). Also optional Q array (largest prime power || n). */
static void factor_block(uint64_t u, uint64_t v, const uint32_t *primes, size_t np,
                         FacStore *fs, uint32_t *Q, uint8_t *iscomp) {
    size_t n = (size_t)(v - u + 1);
    uint32_t *rem = (uint32_t *)malloc(n * 4);
    if (!rem) { fprintf(stderr, "rem alloc fail\n"); exit(1); }
    for (size_t i = 0; i < n; i++) { rem[i] = (uint32_t)(u + i); fs->nf[i] = 0; if (Q) Q[i] = 0; if (iscomp) iscomp[i] = 0; }
    uint64_t sq = (uint64_t)sqrtl((long double)v);
    while ((sq + 1) * (sq + 1) <= v) sq++;
    while (sq * sq > v) sq--;
    for (size_t pi = 0; pi < np; pi++) {
        uint64_t p = primes[pi];
        if (p > sq) break;
        uint64_t start = ((u + p - 1) / p) * p;
        for (uint64_t x = start; x <= v; x += p) {
            size_t i = (size_t)(x - u);
            uint32_t t = rem[i];
            if (t % (uint32_t)p) continue;
            int e = 0; uint32_t pw = 1;
            if (Q && p * p <= x) { if (iscomp) iscomp[i] = 1; }
            while (t % (uint32_t)p == 0) { t /= (uint32_t)p; pw *= (uint32_t)p; e++; }
            rem[i] = t;
            size_t k = fs->nf[i];
            if (k < 10) { fs->fac[i*10 + k] = (uint32_t)p; fs->ex[i*10 + k] = (uint8_t)e; fs->nf[i] = (uint8_t)(k + 1); }
            if (Q && pw > Q[i]) Q[i] = pw;
        }
    }
    for (size_t i = 0; i < n; i++) {
        if (rem[i] > 1) {
            size_t k = fs->nf[i];
            if (k < 10) { fs->fac[i*10 + k] = rem[i]; fs->ex[i*10 + k] = 1; fs->nf[i] = (uint8_t)(k + 1); }
            if (Q && rem[i] > Q[i]) Q[i] = rem[i];
        }
    }
    free(rem);
}

/* Generate sorted divisors >1 prefix sums? We'll generate all divisors sorted and call cb. */
static int cmp_u32(const void *a, const void *b) {
    uint32_t x = *(const uint32_t *)a, y = *(const uint32_t *)b;
    return (x > y) - (x < y);
}

/* Popcount over bit range [0, limit] of bitmap. */
static uint64_t popcount_bits(const uint8_t *bm, uint64_t limit) {
    uint64_t bytes = (limit >> 3) + 1;
    uint64_t cnt = 0;
    for (uint64_t i = 0; i < bytes; i++) cnt += __builtin_popcount((unsigned)bm[i]);
    uint64_t extra = (limit & 7) + 1;
    if (extra < 8) {
        uint8_t mask = (uint8_t)((1u << extra) - 1u);
        /* remove bits above limit in the last byte */
        cnt -= __builtin_popcount((unsigned)(bm[bytes - 1] & ~mask));
    }
    return cnt;
}

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage: %s T W X OUTDIR [CHECK]\n", argv[0]); return 1; }
    uint64_t T = strtoull(argv[1], 0, 10);
    uint64_t W = strtoull(argv[2], 0, 10);
    uint64_t X = strtoull(argv[3], 0, 10);
    const char *outdir = argv[4];
    int do_check = (argc > 5) ? atoi(argv[5]) : 0;

    uint64_t hi = T + W;
    fprintf(stderr, "extend468: T=%llu W=%llu X=%llu hi=%llu\n",
            (unsigned long long)T, (unsigned long long)W, (unsigned long long)X, (unsigned long long)hi);

    size_t bmbytes = (size_t)(X >> 3) + 16;
    uint8_t *bm = (uint8_t *)calloc(bmbytes, 1);
    if (!bm) { fprintf(stderr, "bitmap alloc fail %zu bytes\n", bmbytes); return 1; }

    size_t npr; uint32_t *primes = make_primes((size_t)sqrtl((long double)hi) + 2, &npr);
    fprintf(stderr, "primes up to %llu: %zu\n", (unsigned long long)(sqrtl((long double)hi) + 2), npr);

    /* ---------- Phase 0: collect interval targets > X ---------- */
    HashSet hs; hs_init(&hs, (size_t)(W * 2 + 1024));
    FacStore fs; facstore_alloc(&fs, WIN);
    {
        uint64_t nsum = 0, ndistinct_hi = 0;
        for (uint64_t u = T + 1; u <= hi; u += WIN) {
            uint64_t v = u + WIN - 1; if (v > hi) v = hi;
            size_t nb = (size_t)(v - u + 1);
            factor_block(u, v, primes, npr, &fs, NULL, NULL);
            static uint32_t *divs = NULL; static size_t divcap = 0;
            if (!divs) { divcap = 4096; divs = (uint32_t *)malloc(divcap * 4); }
            for (size_t i = 0; i < nb; i++) {
                if (fs.nf[i] == 0) continue; /* n=1 */
                size_t nd = 1; divs[0] = 1;
                for (size_t k = 0; k < fs.nf[i]; k++) {
                    uint32_t p = fs.fac[i*10+k]; int e = fs.ex[i*10+k];
                    size_t old = nd; uint64_t pw = 1;
                    for (int a = 1; a <= e; a++) {
                        pw *= p;
                        if (nd + old > divcap) { divcap *= 2; divs = (uint32_t *)realloc(divs, divcap * 4); if(!divs){fprintf(stderr,"divs grow fail\n");return 1;} }
                        for (size_t j = 0; j < old; j++) divs[nd++] = (uint32_t)(divs[j] * pw);
                    }
                }
                qsort(divs, nd, 4, cmp_u32);
                uint64_t s = 0;
                for (size_t j = 1; j < nd; j++) {
                    s += divs[j];
                    if (s > X) { hs_insert(&hs, s); ndistinct_hi++; }
                }
            }
        }
        fprintf(stderr, "phase0: interval target values > X: occurrences=%llu distinct=%zu (cap=%zu)\n",
                (unsigned long long)ndistinct_hi, hs.count, hs.cap);
    }

    /* ---------- Phase 1: scan m=2..T, mark union <= X, mark high targets seen ---------- */
    size_t nslabs = (size_t)(X >> SLAB_SHIFT) + 1;
    uint32_t *cnt = (uint32_t *)calloc(nslabs, 4);
    uint32_t *pos = (uint32_t *)malloc(nslabs * 4);
    uint32_t *wpos = (uint32_t *)malloc(nslabs * 4);
    size_t candcap = (size_t)WIN * 12;
    uint64_t *cand = (uint64_t *)malloc(candcap * 8);
    uint32_t *sorted = NULL; size_t sortedcap = 0;
    uint64_t *r = (uint64_t *)malloc((size_t)WIN * 8);
    if (!cnt || !pos || !wpos || !cand || !r) { fprintf(stderr, "phase1 aux alloc fail\n"); return 1; }

    const uint64_t cps[4] = {1000000ULL, 10000000ULL, 100000000ULL, 1000000000ULL};
    const uint64_t Uexp[4] = {811945ULL, 7969334ULL, 78543929ULL, 776649757ULL};
    const uint64_t Rexp[4] = {676495ULL, 6696147ULL, 66416200ULL, 660062620ULL};
    int cpidx = 0;
    uint64_t total_cand = 0, total_high_probes = 0;
    int checkpoint_ok = 1;

#define HANDLE_S(_s) do { \
        uint64_t s_ = (_s); \
        if (s_ <= X) { \
            if (s_ < SLAB_VALS) { bm[s_ >> 3] |= (uint8_t)(1u << (s_ & 7)); } \
            else { \
                if (ncand >= candcap) { \
                    candcap += candcap / 2 + 1024; \
                    cand = (uint64_t *)realloc(cand, candcap * 8); \
                    if (!cand) { fprintf(stderr, "cand grow fail\n"); exit(2); } \
                } \
                cand[ncand++] = s_; \
            } \
        } else { \
            total_high_probes++; \
            uint64_t *p_ = hs_find(&hs, s_); \
            if (p_ && !(*p_ >> 63)) *p_ |= (1ULL << 63); \
        } \
    } while (0)

    uint64_t u = 2;
    while (u <= T) {
        uint64_t v = u + WIN - 1;
        if (v > T) v = T;
        /* split at checkpoint if needed */
        if (cpidx < 4 && cps[cpidx] >= u && cps[cpidx] < v) v = cps[cpidx];
        size_t nb = (size_t)(v - u + 1);

        memset(r, 0, nb * 8);
        size_t ncand = 0;
        uint64_t last = (uint64_t)nb - 1;
        uint64_t sqrtv = (uint64_t)sqrtl((long double)v);
        while ((sqrtv + 1) * (sqrtv + 1) <= v) sqrtv++;
        while (sqrtv * sqrtv > v) sqrtv--;

        /* first sweep: divisors d <= sqrt(n) */
        for (uint64_t d = 2; d <= sqrtv; d++) {
            uint64_t lo = u; if (d * d > lo) lo = d * d;
            uint64_t start = ((lo + d - 1) / d) * d;
            if (start > v) continue;
            for (uint64_t idx = start - u; idx <= last; idx += d) {
                uint64_t s = (r[idx] += d);
                HANDLE_S(s);
            }
        }
        /* second sweep: large divisors e = n/d, d < sqrt(n); e increments by 1 */
        for (uint64_t d = sqrtv; d >= 1; d--) {
            uint64_t lo = u; uint64_t d2 = d * d + 1; if (d2 > lo) lo = d2;
            uint64_t start = ((lo + d - 1) / d) * d;
            if (start > v) { if (d == 1) break; continue; }
            uint64_t e = start / d;
            for (uint64_t idx = start - u; idx <= last; idx += d, e++) {
                uint64_t s = (r[idx] += e);
                HANDLE_S(s);
            }
            if (d == 1) break;
        }
        total_cand += ncand;

        /* flush buckets for candidates > SLAB_VALS via counting sort */
        if (ncand > sortedcap) { sortedcap = ncand + ncand / 2 + 1024; sorted = (uint32_t *)realloc(sorted, sortedcap * 4); if (!sorted) { fprintf(stderr, "sorted grow fail\n"); return 1; } }
        memset(cnt, 0, nslabs * 4);
        for (size_t i = 0; i < ncand; i++) cnt[cand[i] >> SLAB_SHIFT]++;
        uint32_t acc = 0;
        for (size_t s = 0; s < nslabs; s++) { pos[s] = acc; acc += cnt[s]; }
        memcpy(wpos, pos, nslabs * 4);
        for (size_t i = 0; i < ncand; i++) {
            uint64_t s = cand[i];
            uint32_t sl = (uint32_t)(s >> SLAB_SHIFT);
            sorted[wpos[sl]++] = (uint32_t)(s & SLAB_MASK);
        }
        for (size_t sl = 0; sl < nslabs; sl++) {
            uint32_t a = pos[sl], b = wpos[sl];
            if (a == b) continue;
            uint8_t *base = bm + (size_t)sl * (SLAB_VALS >> 3);
            for (uint32_t j = a; j < b; j++) {
                uint32_t off = sorted[j];
                base[off >> 3] |= (uint8_t)(1u << (off & 7));
            }
        }

        /* checkpoints */
        if (cpidx < 4 && v == cps[cpidx]) {
            uint64_t Utot = popcount_bits(bm, X);
            uint64_t Rtot = popcount_bits(bm, cps[cpidx]);
            int ok = (Utot == Uexp[cpidx] && Rtot == Rexp[cpidx]);
            printf("CHECKPOINT n=%llu U=%llu(expected %llu) R=%llu(expected %llu) %s\n",
                   (unsigned long long)cps[cpidx],
                   (unsigned long long)Utot, (unsigned long long)Uexp[cpidx],
                   (unsigned long long)Rtot, (unsigned long long)Rexp[cpidx],
                   ok ? "PASS" : "FAIL");
            fflush(stdout);
            if (!ok) checkpoint_ok = 0;
            cpidx++;
        }
        u = v + 1;
    }
    fprintf(stderr, "phase1 done: total_cand=%llu high_probes=%llu checkpoints=%s\n",
            (unsigned long long)total_cand, (unsigned long long)total_high_probes,
            checkpoint_ok ? "PASS" : "FAIL");

    /* free phase1 buffers (keep bm, hs, primes, fs) */
    free(cnt); free(pos); free(wpos); free(cand); free(sorted); free(r);

    /* ---------- Phase 2: process interval (T, T+W] in order ---------- */
    uint8_t *a_vals = (uint8_t *)malloc((size_t)W);
    if (!a_vals) { fprintf(stderr, "a_vals alloc fail\n"); return 1; }
    uint64_t hist[256]; memset(hist, 0, sizeof(hist));
    uint64_t sum_a = 0, zeros = 0, max_a = 0, max_n = 0;
    uint64_t pi_int = 0, zp_int = 0;
    uint64_t count_ge82 = 0, first_ge82 = 0, curr_record = 81;

    static uint32_t *divs = NULL; static size_t divcap = 0;
    if (!divs) { divcap = 4096; divs = (uint32_t *)malloc(divcap * 4); }
    uint64_t idx_out = 0;
    for (uint64_t b = T + 1; b <= hi; b += WIN) {
        uint64_t e = b + WIN - 1; if (e > hi) e = hi;
        size_t nb = (size_t)(e - b + 1);
        factor_block(b, e, primes, npr, &fs, NULL, NULL);
        for (size_t i = 0; i < nb; i++) {
            uint64_t n = b + i;
            size_t nd = 1; divs[0] = 1;
            for (size_t k = 0; k < fs.nf[i]; k++) {
                uint32_t p = fs.fac[i*10+k]; int ex = fs.ex[i*10+k];
                size_t old = nd; uint64_t pw = 1;
                for (int a = 1; a <= ex; a++) {
                    pw *= p;
                    if (nd + old > divcap) { divcap *= 2; divs = (uint32_t *)realloc(divs, divcap * 4); if(!divs){fprintf(stderr,"divs grow fail\n");return 1;} }
                    for (size_t j = 0; j < old; j++) divs[nd++] = (uint32_t)(divs[j] * pw);
                }
            }
            qsort(divs, nd, 4, cmp_u32);
            uint64_t s = 0;
            uint32_t deb = 0;
            for (size_t j = 1; j < nd; j++) {
                s += divs[j];
                if (s <= X) {
                    uint8_t bit = (uint8_t)(1u << (s & 7));
                    uint8_t *byte = &bm[s >> 3];
                    if (!(*byte & bit)) { *byte |= bit; deb++; }
                } else {
                    uint64_t *p = hs_find(&hs, s);
                    if (!p) { fprintf(stderr, "FATAL: interval high sum %llu not in target hash (n=%llu)\n",
                                      (unsigned long long)s, (unsigned long long)n); return 3; }
                    if (!(*p >> 63)) { *p |= (1ULL << 63); deb++; }
                }
            }
            if (deb > 255) { fprintf(stderr, "a(n) overflow byte n=%llu\n", (unsigned long long)n); return 4; }
            a_vals[idx_out++] = (uint8_t)deb;
            hist[deb]++;
            sum_a += deb;
            if (deb == 0) zeros++;
            if (deb > max_a) { max_a = deb; max_n = n; }
            if (deb >= 82) { if (!count_ge82) first_ge82 = n; count_ge82++; }
            int isprime = (fs.nf[i] == 1 && fs.ex[i*10] == 1 && fs.fac[i*10] == (uint32_t)n);
            if (isprime) { pi_int++; if (deb == 0) zp_int++; }
        }
    }
    facstore_free(&fs);
    free(primes); hs_free(&hs); free(bm);

    /* SHA-256 of a-values */
    Sha sha; sha_init(&sha);
    size_t off = 0;
    while (off < (size_t)W) { size_t take = 1 << 20; if (off + take > (size_t)W) take = (size_t)W - off; sha_update(&sha, a_vals + off, take); off += take; }
    char hex[65]; sha_final_hex(&sha, hex);

    /* write a_values.bin */
    char path[4096];
    snprintf(path, sizeof(path), "%s/a_values.bin", outdir);
    FILE *fp = fopen(path, "wb");
    if (!fp) { fprintf(stderr, "cannot write %s\n", path); return 5; }
    fwrite(a_vals, 1, (size_t)W, fp);
    fclose(fp);

    printf("RESULT T=%llu W=%llu HI=%llu X=%llu\n", (unsigned long long)T, (unsigned long long)W, (unsigned long long)hi, (unsigned long long)X);
    printf("SUM_A=%llu MEAN=%.12f ZERO=%llu MAX_A=%llu MAX_N=%llu PI_INT=%llu ZP_INT=%llu GE82=%llu FIRST_GE82=%llu\n",
           (unsigned long long)sum_a, (double)sum_a / (double)W, (unsigned long long)zeros,
           (unsigned long long)max_a, (unsigned long long)max_n, (unsigned long long)pi_int,
           (unsigned long long)zp_int, (unsigned long long)count_ge82, (unsigned long long)first_ge82);
    printf("SHA256_A=%s\n", hex);
    printf("HIST");
    for (int k = 0; k < 256; k++) if (hist[k]) printf(" %d:%llu", k, (unsigned long long)hist[k]);
    printf("\n");
    printf("CHECKPOINTS_%s\n", checkpoint_ok ? "PASS" : "FAIL");

    /* summary file if outdir has summary name? caller captures stdout */
    free(a_vals);
    return checkpoint_ok ? 0 : 10;
}
