/*
 * search287.c -- exact exhaustive searches for Erdos problem #287
 *
 *   Problem.  For distinct integers 1 < n_1 < ... < n_k with
 *   sum 1/n_i = 1, must some consecutive gap n_{i+1}-n_i be >= 3?
 *
 *   Mode "all N [dump]":  enumerate EVERY solution with n_k <= N.
 *   Mode "dense A":       enumerate every set with gaps in {1,2}
 *                         (a candidate counterexample shape) whose
 *                         smallest element is <= A.
 *
 * All arithmetic is exact: the remainder 1 - sum 1/n_i is kept as the
 * integer P over the fixed common denominator L = lcm(1..N), so
 * 1 - sum 1/n_i = P/L and P == 0 means an exact representation.
 * No floating point is used for any decision.
 *
 * Build: gcc -O3 -march=native -o search287 search287.c
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

/* ------------------------- SHA-256 (FIPS 180-4) ------------------------- */
typedef struct { uint32_t h[8]; uint64_t len; uint8_t buf[64]; size_t n; } sha256;
static const uint32_t SHA_K[64] = {
  0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
  0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
  0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
  0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
  0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,
  0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
  0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,
  0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2};
static uint32_t rotr32(uint32_t x, int n){ return (x >> n) | (x << (32 - n)); }
static void sha_init(sha256 *s){
  s->h[0]=0x6a09e667; s->h[1]=0xbb67ae85; s->h[2]=0x3c6ef372; s->h[3]=0xa54ff53a;
  s->h[4]=0x510e527f; s->h[5]=0x9b05688c; s->h[6]=0x1f83d9ab; s->h[7]=0x5be0cd19;
  s->len=0; s->n=0;
}
static void sha_block(sha256 *s, const uint8_t *p){
  uint32_t w[64];
  for (int i=0;i<16;i++) w[i] = ((uint32_t)p[4*i]<<24)|((uint32_t)p[4*i+1]<<16)|((uint32_t)p[4*i+2]<<8)|p[4*i+3];
  for (int i=16;i<64;i++){
    uint32_t a = w[i-15], b = w[i-2];
    w[i] = w[i-16] + (rotr32(a,7)^rotr32(a,18)^(a>>3)) + w[i-7] + (rotr32(b,17)^rotr32(b,19)^(b>>10));
  }
  uint32_t a=s->h[0],b=s->h[1],c=s->h[2],d=s->h[3],e=s->h[4],f=s->h[5],g=s->h[6],h=s->h[7];
  for (int i=0;i<64;i++){
    uint32_t S1 = rotr32(e,6)^rotr32(e,11)^rotr32(e,25);
    uint32_t ch = (e&f)^(~e&g);
    uint32_t t1 = h + S1 + ch + SHA_K[i] + w[i];
    uint32_t S0 = rotr32(a,2)^rotr32(a,13)^rotr32(a,22);
    uint32_t mj = (a&b)^(a&c)^(b&c);
    uint32_t t2 = S0 + mj;
    h=g; g=f; f=e; e=d+t1; d=c; c=b; b=a; a=t1+t2;
  }
  s->h[0]+=a; s->h[1]+=b; s->h[2]+=c; s->h[3]+=d; s->h[4]+=e; s->h[5]+=f; s->h[6]+=g; s->h[7]+=h;
}
static void sha_update(sha256 *s, const void *data, size_t len){
  const uint8_t *p = data;
  s->len += (uint64_t)len * 8;
  while (len){
    size_t take = 64 - s->n; if (take > len) take = len;
    memcpy(s->buf + s->n, p, take);
    s->n += take; p += take; len -= take;
    if (s->n == 64){ sha_block(s, s->buf); s->n = 0; }
  }
}
static void sha_final(sha256 *s, uint8_t out[32]){
  uint64_t bits = s->len;
  uint8_t pad = 0x80; sha_update(s, &pad, 1);
  uint8_t zero = 0;
  while (s->n != 56) sha_update(s, &zero, 1);
  uint8_t lenb[8];
  for (int i=0;i<8;i++) lenb[i] = (uint8_t)(bits >> (56 - 8*i));
  sha_update(s, lenb, 8);
  for (int i=0;i<8;i++){
    out[4*i]   = (uint8_t)(s->h[i] >> 24);
    out[4*i+1] = (uint8_t)(s->h[i] >> 16);
    out[4*i+2] = (uint8_t)(s->h[i] >> 8);
    out[4*i+3] = (uint8_t)(s->h[i]);
  }
}
static void hex32(const uint8_t h[32], char *out){
  static const char *d = "0123456789abcdef";
  for (int i=0;i<32;i++){ out[2*i] = d[h[i]>>4]; out[2*i+1] = d[h[i]&15]; }
  out[64] = 0;
}

/* ------------------- fixed width big unsigned integers ------------------- */
/* Little endian limbs, exactly W limbs per number (no leading-limb trimming;
   every operation runs over W limbs so all values are plain arrays).       */
static int W;

static void bn_set_ui(uint64_t *a, uint64_t x){ memset(a, 0, (size_t)W*8); a[0] = x; }
static void bn_copy(uint64_t *a, const uint64_t *b){ memcpy(a, b, (size_t)W*8); }
static int bn_cmp(const uint64_t *a, const uint64_t *b){
  for (int i=W-1;i>=0;i--) if (a[i]!=b[i]) return a[i]<b[i] ? -1 : 1;
  return 0;
}
static int bn_is_zero(const uint64_t *a){
  for (int i=0;i<W;i++) if (a[i]) return 0;
  return 1;
}
static void bn_add(uint64_t *a, const uint64_t *b, const uint64_t *c){
  unsigned __int128 carry = 0;
  for (int i=0;i<W;i++){
    unsigned __int128 t = (unsigned __int128)b[i] + c[i] + carry;
    a[i] = (uint64_t)t; carry = t >> 64;
  }
}
static void bn_sub(uint64_t *a, const uint64_t *b, const uint64_t *c){
  unsigned __int128 borrow = 0;
  for (int i=0;i<W;i++){
    unsigned __int128 t = (unsigned __int128)b[i] - c[i] - borrow;
    a[i] = (uint64_t)t; borrow = (t >> 64) ? 1 : 0;
  }
}
static void bn_mul_ui(uint64_t *a, const uint64_t *b, uint64_t x){
  unsigned __int128 carry = 0;
  for (int i=0;i<W;i++){
    unsigned __int128 t = (unsigned __int128)b[i] * x + carry;
    a[i] = (uint64_t)t; carry = t >> 64;
  }
}
static uint64_t bn_div_ui(uint64_t *a, const uint64_t *b, uint64_t x){
  unsigned __int128 rem = 0;
  for (int i=W-1;i>=0;i--){
    unsigned __int128 t = (rem << 64) | b[i];
    a[i] = (uint64_t)(t / x); rem = t % x;
  }
  return (uint64_t)rem;
}
static uint64_t bn_mod_ui(const uint64_t *b, uint64_t x){
  unsigned __int128 rem = 0;
  for (int i=W-1;i>=0;i--) rem = (((rem << 64) | b[i]) % x);
  return (uint64_t)rem;
}
static int bn_bits(const uint64_t *a){
  for (int i=W-1;i>=0;i--) if (a[i]) return i*64 + 64 - __builtin_clzll(a[i]);
  return 0;
}
/* decimal string, caller supplies buffer of >= 3 + 20*ceil(W*64/64) bytes */
static char *bn_to_str(const uint64_t *a, char *buf){
  uint64_t *t = malloc((size_t)W*8); memcpy(t, a, (size_t)W*8);
  char tmp[32*20000]; int pos = 0; /* enough for W <= 512 limbs */
  int nonzero = 0;
  for (int i=W-1;i>=0;i--) if (t[i]) { nonzero = 1; break; }
  if (!nonzero){ strcpy(buf, "0"); free(t); return buf; }
  while (!bn_is_zero(t)){
    uint64_t r = bn_div_ui(t, t, 10000000000000000000ULL); /* 10^19 */
    for (int j=0;j<19;j++){ tmp[pos++] = '0' + (int)(r % 10); r /= 10; }
  }
  while (pos > 1 && tmp[pos-1] == '0') pos--;
  int q = 0;
  for (int i=pos-1;i>=0;i--) buf[q++] = tmp[i];
  buf[q] = 0;
  free(t);
  return buf;
}
/* a = lcm(1..N) */
static void bn_lcm_range(uint64_t *a, int N){
  bn_set_ui(a, 1);
  uint64_t *t = malloc((size_t)W*8);
  for (int i=2;i<=N;i++){
    uint64_t r = bn_mod_ui(a, (uint64_t)i);
    uint64_t g = 1, x = r, y = (uint64_t)i;
    while (y){ uint64_t z = x % y; x = y; y = z; }
    g = x;
    bn_div_ui(t, a, g);
    bn_mul_ui(a, t, (uint64_t)i);
  }
  free(t);
}

/* ------------------------------- helpers -------------------------------- */
static int sol[1 << 20];
static int sol_depth;

/* ============================ mode "all N" ============================= */
static int Nall;
static uint64_t *Lall;
static uint64_t *ldall;   /* ldall[n] = L/n, n = 0..N */
static uint64_t *Sall;    /* Sall[n]  = sum_{i=n..N} L/i, n = 0..N+1 */
static uint64_t *Rpool;
static uint64_t *ndiv;      /* ndiv[n*K + j] : prime power q with q | g_n, top K */
static int NDIVK = 3;
static uint64_t nodes_all;
static uint64_t total_all;
static uint64_t gap_hist[64];
static uint64_t k_hist[64];
static int *example_gap[64];
static int example_len[64];
static sha256 Hseq;
static FILE *dumpf;
static char *linebuf;
static int linecap;

static void record_all(void){
  total_all++;
  int mg = 0;
  for (int i=1;i<sol_depth;i++){ int g = sol[i]-sol[i-1]; if (g > mg) mg = g; }
  int mi = mg < 63 ? mg : 63;
  gap_hist[mi]++;
  int kk = sol_depth < 63 ? sol_depth : 63;
  k_hist[kk]++;
  if (mg < 64 && !example_gap[mi]){
    example_gap[mi] = malloc(sizeof(int)*sol_depth);
    memcpy(example_gap[mi], sol, sizeof(int)*sol_depth);
    example_len[mi] = sol_depth;
  }
  int p = 0;
  for (int i=0;i<sol_depth;i++) p += sprintf(linebuf + p, i ? ",%d" : "%d", sol[i]);
  linebuf[p++] = '\n';
  sha_update(&Hseq, linebuf, (size_t)p);
  if (dumpf) fwrite(linebuf, 1, (size_t)p, dumpf);
}

static void rec_all(const uint64_t *P, int last){
  nodes_all++;
  if (nodes_all % (1ULL << 26) == 0)
    fprintf(stderr, "[all] nodes=%llu solutions=%llu last=%d\n",
            (unsigned long long)nodes_all, (unsigned long long)total_all, last);
  if (bn_is_zero(P)){ record_all(); return; }
  /* first n > last with L/n <= P  (L/n is decreasing in n) */
  int lo = last + 1, hi = Nall, first = Nall + 1;
  while (lo <= hi){
    int mid = (lo + hi) / 2;
    if (bn_cmp(ldall + (size_t)mid*W, P) <= 0){ first = mid; hi = mid - 1; }
    else lo = mid + 1;
  }
  uint64_t *t1 = Rpool + (size_t)(Nall + 1)*W;   /* scratch */
  uint64_t *t2 = Rpool + (size_t)(Nall + 2)*W;   /* scratch */
  for (int n = first; n <= Nall; n++){
    uint64_t *R = Rpool + (size_t)sol_depth*W;
    bn_sub(R, P, ldall + (size_t)n*W);
    if (bn_is_zero(R)){
      sol[sol_depth++] = n; record_all(); sol_depth--; continue;
    }
    /* necessary condition: remainder has denominator dividing lcm(n+1..N),
       i.e. every prime power of g_n = L/lcm(n+1..N) divides R */
    int bad = 0;
    for (int j = 0; j < NDIVK; j++){
      uint64_t q = ndiv[(size_t)n*NDIVK + j];
      if (!q) break;
      if (bn_mod_ui(R, q)){ bad = 1; break; }
    }
    if (bad) continue;
    /* remainder can be at most the sum of all still available terms */
    if (bn_cmp(R, Sall + (size_t)(n+1)*W) > 0) break;
    /* remainder needs at least one term, and no term exceeds 1/N */
    if (bn_cmp(R, ldall + (size_t)Nall*W) < 0) continue;
    /* at most N-n further terms, each at most 1/(n+1):
       need R*(n+1) <= L*(N-n) */
    bn_mul_ui(t1, R, (uint64_t)(n + 1));
    bn_mul_ui(t2, Lall, (uint64_t)(Nall - n));
    if (bn_cmp(t1, t2) > 0) break;
    sol[sol_depth++] = n;
    rec_all(R, n);
    sol_depth--;
  }
}

/* For each n build the list of the (up to NDIVK) largest prime powers q with
   q | g_n = L / lcm(n+1..N).  If a remainder R is completable with denominators
   in (n,N] then g_n | R, so q | R is a necessary condition for each listed q. */
static void build_ndiv(int N){
  ndiv = calloc((size_t)(N+1)*NDIVK, sizeof(uint64_t));
  char *comp = calloc((size_t)N+1, 1);
  for (int i=2;i<=N;i++) if (!comp[i]) for (long long j=(long long)i*i;j<=N;j+=i) comp[j]=1;
  for (int n=2;n<=N;n++){
    uint64_t best[8]; for (int j=0;j<NDIVK;j++) best[j]=0;
    for (int p=2;p<=N;p++){
      if (comp[p]) continue;
      uint64_t pmax = (uint64_t)p; int ep = 1;
      while (pmax * (uint64_t)p <= (uint64_t)N){ pmax *= (uint64_t)p; ep++; }
      int eprime = 0;
      uint64_t pf = pmax;
      for (int f=ep; f>=1; f--, pf /= (uint64_t)p){
        if (((uint64_t)N / pf) * pf > (uint64_t)n){ eprime = f; break; }
      }
      int t = ep - eprime;
      if (t > 0){
        uint64_t q = 1; for (int i=0;i<t;i++) q *= (uint64_t)p;
        for (int j=0;j<NDIVK;j++){
          if (q > best[j]){ for (int l=NDIVK-1;l>j;l--) best[l]=best[l-1]; best[j]=q; break; }
        }
      }
    }
    for (int j=0;j<NDIVK;j++) ndiv[(size_t)n*NDIVK+j] = best[j];
  }
  free(comp);
}

static int run_all(int N, const char *dumpfile){
  Nall = N;
  /* log2 lcm(1..N) ~ 1.44 N bits (psi(N) ~ N); generous limb count */
  W = (int)(1.44 * N / 64.0) + 8;
  Lall = calloc((size_t)W, 8);
  bn_lcm_range(Lall, N);
  fprintf(stderr, "[all] N=%d lcm bits=%d limbs=%d\n", N, bn_bits(Lall), W);
  ldall = calloc((size_t)(N + 2)*W, 8);
  Sall  = calloc((size_t)(N + 3)*W, 8);
  for (int n = 2; n <= N; n++){
    uint64_t r = bn_div_ui(ldall + (size_t)n*W, Lall, (uint64_t)n);
    if (r) { fprintf(stderr, "internal: L not divisible by %d\n", n); return 2; }
  }
  for (int n = N; n >= 2; n--)
    bn_add(Sall + (size_t)n*W, Sall + (size_t)(n+1)*W, ldall + (size_t)n*W);
  build_ndiv(N);
  Rpool = calloc((size_t)(N + 4)*W, 8);
  linecap = 8*N + 64;
  linebuf = malloc((size_t)linecap);
  sha_init(&Hseq);
  dumpf = dumpfile ? fopen(dumpfile, "w") : NULL;
  if (dumpfile && !dumpf){ perror(dumpfile); return 2; }
  uint64_t *Root = calloc((size_t)W, 8);
  bn_copy(Root, Lall);
  sol_depth = 0;
  rec_all(Root, 1);
  if (dumpf) fclose(dumpf);
  uint8_t dig[32]; char hex[65];
  sha_final(&Hseq, dig); hex32(dig, hex);
  printf("mode=all N=%d solutions=%llu nodes=%llu sha256=%s\n",
         N, (unsigned long long)total_all, (unsigned long long)nodes_all, hex);
  printf("k_hist:");
  for (int i=0;i<64;i++) if (k_hist[i]) printf(" k=%d:%llu", i, (unsigned long long)k_hist[i]);
  printf("\n");
  printf("maxgap_hist:");
  for (int i=0;i<64;i++) if (gap_hist[i]) printf(" g=%d:%llu", i, (unsigned long long)gap_hist[i]);
  printf("\n");
  for (int g=0; g<64; g++) if (example_gap[g]){
    printf("example_maxgap=%d:", g);
    for (int i=0;i<example_len[g];i++) printf(" %d", example_gap[g][i]);
    printf("\n");
  }
  free(Root); free(linebuf); free(Rpool); free(Sall); free(ldall); free(Lall); free(ndiv);
  return 0;
}

/* ============================ mode "dense A" =========================== */
/* Enumerate every set S with min(S) = a <= A, all consecutive gaps in {1,2}
   (the shape a counterexample to #287 must have) and sum 1/n = 1.
   For a start a every such set has max  <  cap(a), where cap(a) is chosen so
   that even the smallest possible sum of a 2-syndetic set reaching cap(a)
   already exceeds 1 (checked exactly at run time), so the search is
   exhaustive.  All arithmetic exact over L = lcm(1..Mmax).                  */
static int Adense, Mmax;
static uint64_t *Ld, *ldd, *Sd, *Dpool;
static uint64_t dnodes, dleaves, dsolutions;
static sha256 Hdense;
static int dsol[1 << 16];
static int ddepth;
static char *dbuf;
static uint64_t minP_global[512]; static int minP_global_n; static int minP_global_len;
static int minP_set[1 << 16]; static int minP_set_len;
static int dense_found[64][1 << 12]; static int dense_found_len[64]; static int dense_found_count;

static void dense_record_solution(void){
  dsolutions++;
  if (dense_found_count < 64){
    memcpy(dense_found[dense_found_count], dsol, sizeof(int)*ddepth);
    dense_found_len[dense_found_count] = ddepth;
    dense_found_count++;
  }
  printf("[dense] EXACT SOLUTION FOUND:");
  for (int i=0;i<ddepth;i++) printf(" %d", dsol[i]);
  printf("\n");
}

static void rec_dense(const uint64_t *P, int m){
  dnodes++;
  int any = 0;
  for (int next = m+1; next <= m+2 && next <= Mmax; next++){
    if (bn_cmp(ldd + (size_t)next*W, P) > 0) continue;
    uint64_t *R = Dpool + (size_t)ddepth*W;
    bn_sub(R, P, ldd + (size_t)next*W);
    if (!bn_is_zero(R)){
      if (bn_cmp(R, Sd + (size_t)(next+1)*W) > 0) continue;
      int mn = (next+2 <= Mmax) ? next+2 : ((next+1 <= Mmax) ? next+1 : Mmax+1);
      if (mn <= Mmax && bn_cmp(R, ldd + (size_t)mn*W) < 0) continue;
    }
    any = 1;
    dsol[ddepth++] = next;
    if (bn_is_zero(R)) dense_record_solution();
    else rec_dense(R, next);
    ddepth--;
  }
  if (!any){
    dleaves++;
    if (!bn_is_zero(P)){
      if (minP_global_n == 0 || bn_cmp(P, minP_global) < 0){
        bn_copy(minP_global, P); minP_global_n = 1;
        memcpy(minP_set, dsol, sizeof(int)*ddepth); minP_set_len = ddepth;
      }
    }
  }
}

static int run_dense(int A){
  Adense = A;
  /* generous caps from a floating-point scan, made rigorous below */
  int maxcap = 0;
  int *caps = malloc(sizeof(int)*(A+2));
  for (int a=2;a<=A;a++){
    double s = 0; int t = 0;
    while (s <= 1.0){ s += 1.0/(a+1+2*t); t++; }
    caps[a] = a + 2*t + 4;
    if (caps[a] > maxcap) maxcap = caps[a];
  }
  Mmax = maxcap;
  W = (int)(1.44 * Mmax / 64.0) + 8;
  Ld = calloc((size_t)W, 8); bn_lcm_range(Ld, Mmax);
  fprintf(stderr, "[dense] A=%d Mmax=%d lcm bits=%d limbs=%d\n", A, Mmax, bn_bits(Ld), W);
  ldd = calloc((size_t)(Mmax+2)*W, 8);
  Sd  = calloc((size_t)(Mmax+3)*W, 8);
  for (int n=2;n<=Mmax;n++){
    uint64_t r = bn_div_ui(ldd + (size_t)n*W, Ld, (uint64_t)n);
    if (r){ fprintf(stderr, "internal: not divisible %d\n", n); return 2; }
  }
  for (int n=Mmax;n>=2;n--) bn_add(Sd + (size_t)n*W, Sd + (size_t)(n+1)*W, ldd + (size_t)n*W);
  /* rigorous cap check: the pair lower bound through Mmax already exceeds 1 */
  uint64_t *acc = calloc((size_t)W, 8);
  for (int a=2;a<=A;a++){
    bn_set_ui(acc, 0);
    for (int t=0; a+2*t+1 <= Mmax; t++)
      bn_add(acc, acc, ldd + (size_t)(a+2*t+1)*W);
    if (bn_cmp(acc, Ld) <= 0){
      fprintf(stderr, "[dense] cap not rigorous for a=%d\n", a);
      return 2;
    }
  }
  free(acc);
  Dpool = calloc((size_t)(Mmax+4)*W, 8);
  dbuf = malloc((size_t)(20*Mmax + 64));
  sha_init(&Hdense);
  uint64_t total_nodes = 0, total_leaves = 0;
  char *num = malloc((size_t)(3 + 20*W));
  char *agg = malloc((size_t)(128 + 20*W));
  if (W > 512){ fprintf(stderr, "[dense] W too large for minP buffer\n"); return 2; }
  for (int a=2;a<=A;a++){
    dnodes = dleaves = 0;
    minP_global_n = 0;
    uint64_t *P = Dpool + (size_t)(Mmax+1)*W;
    bn_sub(P, Ld, ldd + (size_t)a*W);       /* first element is a */
    dsol[0] = a; ddepth = 1;
    if (bn_is_zero(P)) dense_record_solution();
    else rec_dense(P, a);
    total_nodes += dnodes; total_leaves += dleaves;
    int len = sprintf(agg, "a=%d:nodes=%llu:leaves=%llu:minP=",
                      a, (unsigned long long)dnodes, (unsigned long long)dleaves);
    if (minP_global_n) len += sprintf(agg+len, "%s", bn_to_str(minP_global, num));
    else len += sprintf(agg+len, "none");
    len += sprintf(agg+len, "\n");
    sha_update(&Hdense, agg, (size_t)len);
    printf("dense a=%d nodes=%llu leaves=%llu minP=%s\n", a,
           (unsigned long long)dnodes, (unsigned long long)dleaves,
           minP_global_n ? bn_to_str(minP_global, num) : "none");
    if (minP_global_n && minP_set_len && a <= A){
      printf("  best near miss a=%d:", a);
      for (int i=0;i<minP_set_len;i++) printf(" %d", minP_set[i]);
      printf("  sum=1-%s/%s\n", bn_to_str(minP_global, num), bn_to_str(Ld, dbuf));
    }
  }
  uint8_t dig[32]; char hex[65];
  sha_final(&Hdense, dig); hex32(dig, hex);
  printf("mode=dense A=%d Mmax=%d exact_solutions=%llu nodes=%llu leaves=%llu sha256=%s\n",
         A, Mmax, (unsigned long long)dsolutions,
         (unsigned long long)total_nodes, (unsigned long long)total_leaves, hex);
  free(agg); free(num); free(dbuf); free(Dpool); free(Sd); free(ldd); free(Ld); free(caps);
  return 0;
}

int main(int argc, char **argv){
  if (argc >= 3 && !strcmp(argv[1], "all")){
    int N = atoi(argv[2]);
    const char *dump = argc >= 4 ? argv[4-1] : NULL;
    return run_all(N, dump);
  }
  if (argc >= 3 && !strcmp(argv[1], "dense")){
    return run_dense(atoi(argv[2]));
  }
  fprintf(stderr, "usage: %s all N [dumpfile] | dense A\n", argv[0]);
  return 2;
}

