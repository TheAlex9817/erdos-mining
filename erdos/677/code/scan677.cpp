// scan677.cpp -- exact bounded scans for Erdos problem #677.
//
//   M(n,k) = lcm(n+1, ..., n+k),  n >= 0, k >= 1.
//   Question: is M(n,k) != M(m,k) for every m >= n+k?
//
// EXACTNESS ARGUMENT (no probabilistic assumption, no floating point).
// For a window we compute a 64-bit fingerprint h(n,k) from the exact
// exponent vector of M(n,k): one exponent per prime, the maximum of the
// p-adic valuations in the window.  The fingerprint is a commutative
// combination of the (prime, exponent) pairs, so two equal exponent
// vectors always have equal fingerprints.  Hence every pair of equal LCMs
// lies in a group of entries with equal fingerprints.  The program
// re-factors every member of every such group and compares exponent
// vectors exactly, so the reported list of equal pairs is complete: the
// fingerprint is only a partition filter and a collision can only create
// extra work, never hide an equality.
//
// The smallest-prime-factor sieve and all arithmetic are exact integer
// operations (uint32/uint64).  The only hashing outside the filter is
// SHA-256, used to fingerprint the raw (n, h) stream for log integrity.
//
// Modes:
//   scan677 samek --kmin K0 --kmax K1 --N N [--threads T] [--out DIR]
//                 [--chunk-bits B]
//   scan677 cross --K K --N N [--threads T] [--out DIR]
//   scan677 probe --kmin K0 --kmax K1 --N N --count C --seed S
//   scan677 selftest
//
// Compile: g++ -O2 -std=c++17 -pthread -o scan677 scan677.cpp

#include <algorithm>
#include <chrono>
#include <cinttypes>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <functional>
#include <queue>
#include <string>
#include <thread>
#include <utility>
#include <vector>

namespace {

using Clock = std::chrono::steady_clock;

// --------------------------------------------------------------- hashing
// splitmix64 finaliser (public-domain mixer, Steele et al. style).
inline uint64_t splitmix64(uint64_t z) {
  z += 0x9E3779B97F4A7C15ull;
  z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ull;
  z = (z ^ (z >> 27)) * 0x94D049BB133111EBull;
  return z ^ (z >> 31);
}

// Contribution of one (prime, exponent) pair.  p <= 4e9, e <= 63.
inline uint64_t pair_hash(uint32_t p, uint8_t e) {
  return splitmix64(((uint64_t)p << 8) | (uint64_t)e);
}

// ---------------------------------------------------------------- SHA-256
struct Sha256 {
  uint32_t h[8];
  uint64_t total;
  uint8_t buf[64];
  size_t buflen;

  Sha256() { reset(); }
  void reset() {
    static const uint32_t iv[8] = {0x6a09e667u, 0xbb67ae85u, 0x3c6ef372u,
                                  0xa54ff53au, 0x510e527fu, 0x9b05688cu,
                                  0x1f83d9abu, 0x5be0cd19u};
    std::memcpy(h, iv, sizeof h);
    total = 0;
    buflen = 0;
  }
  static uint32_t rotr(uint32_t x, int n) {
    return (x >> n) | (x << (32 - n));
  }
  void compress(const uint8_t* p) {
    static const uint32_t K[64] = {
        0x428a2f98u, 0x71374491u, 0xb5c0fbcfu, 0xe9b5dba5u, 0x3956c25bu,
        0x59f111f1u, 0x923f82a4u, 0xab1c5ed5u, 0xd807aa98u, 0x12835b01u,
        0x243185beu, 0x550c7dc3u, 0x72be5d74u, 0x80deb1feu, 0x9bdc06a7u,
        0xc19bf174u, 0xe49b69c1u, 0xefbe4786u, 0x0fc19dc6u, 0x240ca1ccu,
        0x2de92c6fu, 0x4a7484aau, 0x5cb0a9dcu, 0x76f988dau, 0x983e5152u,
        0xa831c66du, 0xb00327c8u, 0xbf597fc7u, 0xc6e00bf3u, 0xd5a79147u,
        0x06ca6351u, 0x14292967u, 0x27b70a85u, 0x2e1b2138u, 0x4d2c6dfcu,
        0x53380d13u, 0x650a7354u, 0x766a0abbu, 0x81c2c92eu, 0x92722c85u,
        0xa2bfe8a1u, 0xa81a664bu, 0xc24b8b70u, 0xc76c51a3u, 0xd192e819u,
        0xd6990624u, 0xf40e3585u, 0x106aa070u, 0x19a4c116u, 0x1e376c08u,
        0x2748774cu, 0x34b0bcb5u, 0x391c0cb3u, 0x4ed8aa4au, 0x5b9cca4fu,
        0x682e6ff3u, 0x748f82eeu, 0x78a5636fu, 0x84c87814u, 0x8cc70208u,
        0x90befffau, 0xa4506cebu, 0xbef9a3f7u, 0xc67178f2u};
    uint32_t w[64];
    for (int i = 0; i < 16; ++i)
      w[i] = ((uint32_t)p[4 * i] << 24) | ((uint32_t)p[4 * i + 1] << 16) |
             ((uint32_t)p[4 * i + 2] << 8) | (uint32_t)p[4 * i + 3];
    for (int i = 16; i < 64; ++i) {
      uint32_t s0 = rotr(w[i - 15], 7) ^ rotr(w[i - 15], 18) ^ (w[i - 15] >> 3);
      uint32_t s1 = rotr(w[i - 2], 17) ^ rotr(w[i - 2], 19) ^ (w[i - 2] >> 10);
      w[i] = w[i - 16] + s0 + w[i - 7] + s1;
    }
    uint32_t a = h[0], b = h[1], c = h[2], d = h[3];
    uint32_t e = h[4], f = h[5], g = h[6], hh = h[7];
    for (int i = 0; i < 64; ++i) {
      uint32_t S1 = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25);
      uint32_t ch = (e & f) ^ (~e & g);
      uint32_t t1 = hh + S1 + ch + K[i] + w[i];
      uint32_t S0 = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22);
      uint32_t maj = (a & b) ^ (a & c) ^ (b & c);
      uint32_t t2 = S0 + maj;
      hh = g; g = f; f = e; e = d + t1;
      d = c; c = b; b = a; a = t1 + t2;
    }
    h[0] += a; h[1] += b; h[2] += c; h[3] += d;
    h[4] += e; h[5] += f; h[6] += g; h[7] += hh;
  }
  void update(const void* data, size_t len) {
    const uint8_t* p = static_cast<const uint8_t*>(data);
    total += len;
    if (buflen) {
      size_t take = std::min(len, 64 - buflen);
      std::memcpy(buf + buflen, p, take);
      buflen += take; p += take; len -= take;
      if (buflen == 64) { compress(buf); buflen = 0; }
    }
    while (len >= 64) { compress(p); p += 64; len -= 64; }
    if (len) { std::memcpy(buf, p, len); buflen = len; }
  }
  void final(uint8_t out[32]) {
    uint64_t bits = total * 8;
    uint8_t one = 0x80, zero = 0;
    update(&one, 1);
    while (buflen != 56) update(&zero, 1);
    uint8_t lenb[8];
    for (int i = 0; i < 8; ++i) lenb[i] = (uint8_t)(bits >> (56 - 8 * i));
    update(lenb, 8);
    for (int i = 0; i < 8; ++i) {
      out[4 * i] = (uint8_t)(h[i] >> 24);
      out[4 * i + 1] = (uint8_t)(h[i] >> 16);
      out[4 * i + 2] = (uint8_t)(h[i] >> 8);
      out[4 * i + 3] = (uint8_t)h[i];
    }
  }
};

std::string to_hex(const uint8_t* p, size_t n) {
  static const char* d = "0123456789abcdef";
  std::string s;
  s.reserve(2 * n);
  for (size_t i = 0; i < n; ++i) { s += d[p[i] >> 4]; s += d[p[i] & 15]; }
  return s;
}

// ------------------------------------------------------- smallest prime factor
std::vector<uint32_t> g_spf;

void build_spf(uint32_t n) {
  g_spf.assign((size_t)n + 1, 0);
  for (uint32_t i = 2; i <= n; ++i) {
    if (g_spf[i] != 0) continue;
    g_spf[i] = i;
    if ((uint64_t)i * i > n) continue;
    for (uint64_t j = (uint64_t)i * i; j <= n; j += i)
      if (g_spf[j] == 0) g_spf[(size_t)j] = i;
  }
}

// ------------------------------------------------------- max-exponent table
// Open-addressing table keyed by prime with per-prime counts of exponents in
// the current window; a generation stamp makes clearing free.  A slot holds
// the current maximum exponent for its prime.
struct MaxTable {
  struct Slot { uint32_t p; uint32_t gen; uint8_t e; };
  static constexpr uint32_t SIZE = 4096;  // power of two
  Slot t[SIZE];
  uint16_t used[SIZE];
  int nused;
  uint32_t gen;

  void begin(uint32_t g) { gen = g; nused = 0; }

  inline void add(uint32_t p, uint8_t e) {
    uint32_t i = (p * 2654435761u) & (SIZE - 1);
    while (t[i].gen == gen && t[i].p != p) i = (i + 1) & (SIZE - 1);
    if (t[i].gen != gen) {
      t[i].p = p; t[i].e = e; t[i].gen = gen;
      used[nused++] = (uint16_t)i;
    } else if (e > t[i].e) {
      t[i].e = e;
    }
  }

  uint64_t hash() const {
    uint64_t hx = 0, hs = 0;
    for (int j = 0; j < nused; ++j) {
      const Slot& s = t[used[j]];
      uint64_t v = pair_hash(s.p, s.e);
      hx ^= v;
      hs += v;
    }
    return hx ^ (hs * 0x9E3779B97F4A7C15ull);
  }
};

inline void factor_into(MaxTable& mt, uint32_t x) {
  while (x > 1) {
    uint32_t q = g_spf[x];
    uint8_t c = 0;
    do { x /= q; ++c; } while (x > 1 && g_spf[x] == q);
    mt.add(q, c);
  }
}

// Exact exponent vector of M(n,k), sorted by prime.
struct Vec {
  int len = 0;
  uint32_t p[512];
  uint8_t e[512];
};

bool vec_eq(const Vec& a, const Vec& b) {
  if (a.len != b.len) return false;
  for (int i = 0; i < a.len; ++i)
    if (a.p[i] != b.p[i] || a.e[i] != b.e[i]) return false;
  return true;
}

std::string vec_str(const Vec& v) {
  std::string s;
  char buf[32];
  for (int i = 0; i < v.len; ++i) {
    if (i) s += '*';
    if (v.e[i] == 1) std::snprintf(buf, sizeof buf, "%" PRIu32, v.p[i]);
    else std::snprintf(buf, sizeof buf, "%" PRIu32 "^%u", v.p[i], v.e[i]);
    s += buf;
  }
  if (s.empty()) s = "1";
  return s;
}

void window_vec(uint32_t n, uint32_t k, Vec& v) {
  MaxTable mt{};  // zero-initialised: generation 0 is empty
  mt.begin(1);
  for (uint32_t i = 1; i <= k; ++i) factor_into(mt, n + i);
  std::pair<uint32_t, uint8_t> tmp[MaxTable::SIZE];
  int cnt = 0;
  for (int j = 0; j < mt.nused; ++j) {
    const MaxTable::Slot& s = mt.t[mt.used[j]];
    tmp[cnt++] = {s.p, s.e};
  }
  std::sort(tmp, tmp + cnt);
  v.len = cnt;
  for (int j = 0; j < cnt; ++j) { v.p[j] = tmp[j].first; v.e[j] = tmp[j].second; }
}

// ------------------------------------------------------------------ entries
struct Entry {
  uint64_t h;
  uint32_t n;
  uint32_t k;
};

bool entry_cmp(const Entry& a, const Entry& b) {
  if (a.h != b.h) return a.h < b.h;
  return a.n < b.n;
}

struct Run { size_t pos, end; };

// Merge sorted runs, calling on_group for every maximal group of equal keys.
void merge_runs(const std::vector<Entry>& entries, std::vector<Run>& runs,
                const std::function<void(std::vector<Entry>&)>& on_group) {
  auto cmp = [&entries, &runs](int a, int b) {
    uint64_t ha = entries[runs[a].pos].h, hb = entries[runs[b].pos].h;
    if (ha != hb) return ha > hb;
    return a > b;
  };
  std::priority_queue<int, std::vector<int>, decltype(cmp)> pq(cmp);
  for (size_t t = 0; t < runs.size(); ++t)
    if (runs[t].pos < runs[t].end) pq.push((int)t);
  std::vector<Entry> group;
  while (!pq.empty()) {
    uint64_t h = entries[runs[pq.top()].pos].h;
    group.clear();
    while (!pq.empty() && entries[runs[pq.top()].pos].h == h) {
      int t = pq.top(); pq.pop();
      group.push_back(entries[runs[t].pos]);
      if (++runs[t].pos < runs[t].end) pq.push(t);
    }
    on_group(group);
  }
}

// --------------------------------------------------------------- arguments
struct Args {
  uint32_t kmin = 2, kmax = 12, N = 1000000, threads = 0;
  uint32_t count = 100, seed = 1, K = 12, chunk_bits = 20;
  std::string out = "certificates";
};

// ----------------------------------------------------------- same-k scanning
void run_samek(const Args& a) {
  const uint32_t CHUNK = 1u << a.chunk_bits;
  uint32_t T = a.threads;
  std::vector<Entry> entries((size_t)a.N + 1);

  for (uint32_t k = a.kmin; k <= a.kmax; ++k) {
    auto t0 = Clock::now();
    uint64_t nchunks = ((uint64_t)a.N + 1 + CHUNK - 1) / CHUNK;
    std::vector<uint64_t> c0((size_t)T + 1);
    for (uint32_t t = 0; t <= T; ++t) c0[t] = nchunks * t / T;
    std::vector<std::string> digests(nchunks);
    std::vector<Run> runs(T);
    std::vector<std::thread> th;
    for (uint32_t t = 0; t < T; ++t) {
      th.emplace_back([&, t] {
        uint64_t nlo = c0[t] * CHUNK;
        uint64_t nhi = std::min<uint64_t>((uint64_t)a.N + 1, c0[t + 1] * CHUNK);
        MaxTable mt{};
        for (uint64_t n = nlo; n < nhi; ++n) {
          mt.begin((uint32_t)(n + 1));
          for (uint32_t i = 1; i <= k; ++i) factor_into(mt, (uint32_t)(n + i));
          entries[(size_t)n] = {mt.hash(), (uint32_t)n, 0};
        }
        for (uint64_t c = c0[t]; c < c0[t + 1]; ++c) {
          Sha256 sha;
          uint64_t lo = c * CHUNK;
          uint64_t hi = std::min<uint64_t>((uint64_t)a.N + 1, lo + CHUNK);
          for (uint64_t n = lo; n < hi; ++n) {
            uint8_t b[12];
            uint32_t nn = entries[(size_t)n].n;
            uint64_t hh = entries[(size_t)n].h;
            for (int i = 0; i < 4; ++i) b[i] = (uint8_t)(nn >> (8 * i));
            for (int i = 0; i < 8; ++i) b[4 + i] = (uint8_t)(hh >> (8 * i));
            sha.update(b, 12);
          }
          uint8_t d[32];
          sha.final(d);
          digests[c] = to_hex(d, 32);
        }
        runs[t] = {(size_t)nlo, (size_t)nhi};
        std::sort(entries.begin() + nlo, entries.begin() + nhi, entry_cmp);
      });
    }
    for (auto& x : th) x.join();

    char path[512];
    std::snprintf(path, sizeof path, "%s/samek_k%02u_N%u.txt", a.out.c_str(), k,
                  a.N);
    FILE* f = std::fopen(path, "w");
    if (!f) { std::perror(path); std::exit(1); }

    uint64_t nclasses = 0, npairs = 0, maxdist = 0, mindist = UINT64_MAX,
             disjoint = 0, hash_groups_multi = 0, group_entries = 0;
    merge_runs(entries, runs, [&](std::vector<Entry>& g) {
      if (g.size() < 2) return;
      ++hash_groups_multi;
      group_entries += g.size();
      std::sort(g.begin(), g.end(),
                [](const Entry& x, const Entry& y) { return x.n < y.n; });
      std::vector<Vec> vs(g.size());
      for (size_t i = 0; i < g.size(); ++i) window_vec(g[i].n, k, vs[i]);
      std::vector<int> cid(g.size(), -1);
      int ncls = 0;
      for (size_t i = 0; i < g.size(); ++i) {
        if (cid[i] != -1) continue;
        cid[i] = ncls;
        for (size_t j = i + 1; j < g.size(); ++j)
          if (cid[j] == -1 && vec_eq(vs[i], vs[j])) cid[j] = ncls;
        ++ncls;
      }
      for (int c = 0; c < ncls; ++c) {
        std::vector<uint32_t> mem;
        size_t first = 0;
        for (size_t i = 0; i < g.size(); ++i)
          if (cid[i] == c) { if (mem.empty()) first = i; mem.push_back(g[i].n); }
        if (mem.size() < 2) continue;
        ++nclasses;
        uint64_t md = 0, dj = 0, np = 0;
        for (size_t i = 0; i < mem.size(); ++i)
          for (size_t j = i + 1; j < mem.size(); ++j) {
            uint64_t d = (uint64_t)mem[j] - mem[i];
            md = std::max(md, d);
            if (d < mindist) mindist = d;
            if (mem[j] >= (uint64_t)mem[i] + k) ++dj;
            ++np;
          }
        npairs += np;
        disjoint += dj;
        maxdist = std::max(maxdist, md);
        std::fprintf(f, "CLASS k=%u size=%zu maxdist=%" PRIu64
                        " disjoint=%" PRIu64 " ns=",
                     k, mem.size(), md, dj);
        for (size_t i = 0; i < mem.size(); ++i)
          std::fprintf(f, "%s%u", i ? "," : "", mem[i]);
        std::fprintf(f, " vec=%s\n", vec_str(vs[first]).c_str());
      }
    });
    if (mindist == UINT64_MAX) mindist = 0;
    double secs = std::chrono::duration<double>(Clock::now() - t0).count();
    std::fprintf(
        f,
        "SUMMARY mode=samek k=%u N=%u threads=%u chunk_bits=%u "
        "hash=splitmix64-xor-sum-v1 entries=%u hash_groups_multi=%" PRIu64
        " group_entries=%" PRIu64 " equal_classes=%" PRIu64
        " equal_pairs=%" PRIu64 " min_distance=%" PRIu64
        " max_distance=%" PRIu64 " disjoint_pairs=%" PRIu64 "\n",
        k, a.N, T, a.chunk_bits, a.N + 1, hash_groups_multi, group_entries,
        nclasses, npairs, mindist, maxdist, disjoint);
    for (uint64_t c = 0; c < nchunks; ++c) {
      uint64_t n0 = c * CHUNK;
      uint64_t n1 = std::min<uint64_t>((uint64_t)a.N, n0 + CHUNK - 1);
      std::fprintf(f,
                   "CHUNK id=%" PRIu64 " n0=%" PRIu64 " n1=%" PRIu64
                   " sha256=%s\n",
                   c, n0, n1, digests[c].c_str());
    }
    std::fclose(f);
    std::printf(
        "k=%u N=%u classes=%" PRIu64 " pairs=%" PRIu64
        " maxdist=%" PRIu64 " disjoint=%" PRIu64 " secs=%.2f -> %s\n",
        k, a.N, nclasses, npairs, maxdist, disjoint, secs, path);
    std::fflush(stdout);
  }
}

// ------------------------------------------------------- cross-length search
void run_cross(const Args& a) {
  const uint32_t K = a.K;
  const uint64_t per = (uint64_t)a.N + 1;
  const uint64_t total = per * (K - 1);
  std::vector<Entry> entries((size_t)total);
  std::vector<Run> runs(K - 1);
  std::vector<std::thread> th;
  for (uint32_t k = 2; k <= K; ++k) {
    th.emplace_back([&, k] {
      Entry* base = entries.data() + (uint64_t)(k - 2) * per;
      MaxTable mt{};
      for (uint32_t n = 0; n <= a.N; ++n) {
        mt.begin(n + 1);
        for (uint32_t i = 1; i <= k; ++i) factor_into(mt, n + i);
        base[n] = {mt.hash(), n, k};
      }
      std::sort(base, base + per, entry_cmp);
      size_t off = (size_t)(base - entries.data());
      runs[k - 2] = {off, off + (size_t)per};
    });
  }
  for (auto& x : th) x.join();

  auto t0 = Clock::now();
  uint64_t nclasses = 0, npairs = 0, disjoint = 0, discross = 0, dissame = 0;
  uint64_t dis_l_ge_k = 0, dis_l_lt_k = 0, maxdist = 0;

  char path[512];
  std::snprintf(path, sizeof path, "%s/cross_K%u_N%u.txt", a.out.c_str(), K,
                a.N);
  FILE* f = std::fopen(path, "w");
  if (!f) { std::perror(path); std::exit(1); }

  merge_runs(entries, runs, [&](std::vector<Entry>& g) {
    if (g.size() < 2) return;
    std::sort(g.begin(), g.end(), [](const Entry& x, const Entry& y) {
      if (x.n != y.n) return x.n < y.n;
      return x.k < y.k;
    });
    std::vector<Vec> vs(g.size());
    for (size_t i = 0; i < g.size(); ++i) window_vec(g[i].n, g[i].k, vs[i]);
    std::vector<int> cid(g.size(), -1);
    int ncls = 0;
    for (size_t i = 0; i < g.size(); ++i) {
      if (cid[i] != -1) continue;
      cid[i] = ncls;
      for (size_t j = i + 1; j < g.size(); ++j)
        if (cid[j] == -1 && vec_eq(vs[i], vs[j])) cid[j] = ncls;
      ++ncls;
    }
    for (int c = 0; c < ncls; ++c) {
      std::vector<size_t> idx;
      for (size_t i = 0; i < g.size(); ++i)
        if (cid[i] == c) idx.push_back(i);
      if (idx.size() < 2) continue;
      ++nclasses;
      uint64_t np = 0, dj = 0, dc = 0, ds = 0, dlk = 0, dkl = 0, md = 0;
      for (size_t x = 0; x < idx.size(); ++x)
        for (size_t y = x + 1; y < idx.size(); ++y) {
          const Entry& u = g[idx[x]];
          const Entry& v = g[idx[y]];
          // idx sorted by (n, k): u.n <= v.n
          uint64_t d = (uint64_t)v.n - u.n;
          md = std::max(md, d);
          ++np;
          if ((uint64_t)v.n >= (uint64_t)u.n + u.k) {
            ++dj;
            if (u.k == v.k) ++ds; else ++dc;
            if (v.k >= u.k) ++dlk; else ++dkl;
          }
        }
      npairs += np;
      disjoint += dj;
      discross += dc;
      dissame += ds;
      dis_l_ge_k += dlk;
      dis_l_lt_k += dkl;
      maxdist = std::max(maxdist, md);
      std::fprintf(f, "XCLASS size=%zu pairs=%" PRIu64 " disjoint=%" PRIu64
                      " maxdist=%" PRIu64 "\n",
                   idx.size(), np, dj, md);
      for (size_t i : idx) std::fprintf(f, "  M %u %u\n", g[i].n, g[i].k);
      std::fprintf(f, "  VEC %s\n", vec_str(vs[idx[0]]).c_str());
    }
  });
  double secs = std::chrono::duration<double>(Clock::now() - t0).count();
  std::fprintf(
      f,
      "SUMMARY mode=cross K=%u N=%u entries=%" PRIu64
      " classes=%" PRIu64 " pairs=%" PRIu64 " disjoint_pairs=%" PRIu64
      " disjoint_cross=%" PRIu64 " disjoint_samek=%" PRIu64
      " disjoint_l_ge_k=%" PRIu64 " disjoint_l_lt_k=%" PRIu64
      " maxdist=%" PRIu64 "\n",
      K, a.N, total, nclasses, npairs, disjoint, discross, dissame, dis_l_ge_k,
      dis_l_lt_k, maxdist);
  std::fclose(f);
  std::printf(
      "cross K=%u N=%u classes=%" PRIu64 " pairs=%" PRIu64
      " disjoint=%" PRIu64 " cross=%" PRIu64 " samek=%" PRIu64
      " l_ge_k=%" PRIu64 " l_lt_k=%" PRIu64 " secs=%.2f -> %s\n",
      K, a.N, nclasses, npairs, disjoint, discross, dissame, dis_l_ge_k,
      dis_l_lt_k, secs, path);
}

// --------------------------------------------------------------- probe mode
void run_probe(const Args& a) {
  uint64_t s = a.seed;
  for (uint32_t i = 0; i < a.count; ++i) {
    s = splitmix64(s);
    uint32_t k = a.kmin + (uint32_t)(s % (a.kmax - a.kmin + 1));
    s = splitmix64(s);
    if (a.N < k) { std::fprintf(stderr, "N < k\n"); std::exit(1); }
    uint32_t n = (uint32_t)(s % ((uint64_t)a.N - k + 1));
    MaxTable mt{};
    mt.begin(n + 1);
    for (uint32_t j = 1; j <= k; ++j) factor_into(mt, n + j);
    Vec v;
    window_vec(n, k, v);
    std::printf("PROBE n=%u k=%u h=%016" PRIx64 " vec=%s\n", n, k, mt.hash(),
                vec_str(v).c_str());
  }
}

// ---------------------------------------------------------------- selftest
int selftest() {
  // SHA-256 known answers.
  {
    Sha256 s;
    s.update("abc", 3);
    uint8_t d[32];
    s.final(d);
    std::string got = to_hex(d, 32);
    std::string want =
        "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad";
    if (got != want) {
      std::fprintf(stderr, "sha256(abc) FAIL %s\n", got.c_str());
      return 1;
    }
    Sha256 e;
    e.final(d);
    if (to_hex(d, 32) !=
        "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855") {
      std::fprintf(stderr, "sha256(empty) FAIL\n");
      return 1;
    }
  }
  build_spf(1000000);
  Vec v;
  window_vec(0, 5, v);
  if (vec_str(v) != "2^2*3*5") { std::fprintf(stderr, "M(0,5) FAIL %s\n", vec_str(v).c_str()); return 1; }
  window_vec(4, 5, v);
  if (vec_str(v) != "2^3*3^2*5*7") { std::fprintf(stderr, "M(4,5) FAIL %s\n", vec_str(v).c_str()); return 1; }
  Vec x, y;
  window_vec(4, 3, x);
  window_vec(13, 2, y);
  if (!vec_eq(x, y) || vec_str(x) != "2*3*5*7") { std::fprintf(stderr, "M(4,3)=M(13,2) FAIL\n"); return 1; }
  window_vec(3, 4, x);
  window_vec(19, 2, y);
  if (!vec_eq(x, y) || vec_str(x) != "2^2*3*5*7") { std::fprintf(stderr, "M(3,4)=M(19,2) FAIL\n"); return 1; }
  window_vec(2, 3, x);
  window_vec(3, 3, y);
  if (!vec_eq(x, y)) { std::fprintf(stderr, "M(2,3)=M(3,3) FAIL\n"); return 1; }
  std::printf("selftest PASS\n");
  return 0;
}

}  // namespace

int main(int argc, char** argv) {
  if (argc < 2) {
    std::fprintf(stderr,
                 "usage: %s samek|cross|probe|selftest [--key value ...]\n",
                 argv[0]);
    return 2;
  }
  std::string mode = argv[1];
  Args a;
  for (int i = 2; i < argc; i += 2) {
    if (i + 1 >= argc) { std::fprintf(stderr, "missing value for %s\n", argv[i]); return 2; }
    std::string key = argv[i], val = argv[i + 1];
    if (key == "--kmin") a.kmin = (uint32_t)std::strtoul(val.c_str(), nullptr, 10);
    else if (key == "--kmax") a.kmax = (uint32_t)std::strtoul(val.c_str(), nullptr, 10);
    else if (key == "--N") a.N = (uint32_t)std::strtoul(val.c_str(), nullptr, 10);
    else if (key == "--threads") a.threads = (uint32_t)std::strtoul(val.c_str(), nullptr, 10);
    else if (key == "--count") a.count = (uint32_t)std::strtoul(val.c_str(), nullptr, 10);
    else if (key == "--seed") a.seed = (uint32_t)std::strtoul(val.c_str(), nullptr, 10);
    else if (key == "--K") a.K = (uint32_t)std::strtoul(val.c_str(), nullptr, 10);
    else if (key == "--chunk-bits") a.chunk_bits = (uint32_t)std::strtoul(val.c_str(), nullptr, 10);
    else if (key == "--out") a.out = val;
    else { std::fprintf(stderr, "unknown option %s\n", key.c_str()); return 2; }
  }
  if (mode == "selftest") return selftest();
  if (a.threads == 0) {
    a.threads = std::thread::hardware_concurrency();
    if (a.threads == 0) a.threads = 1;
  }
  if (mode == "samek") {
    if (a.kmin < 2 || a.kmax < a.kmin) { std::fprintf(stderr, "bad k range\n"); return 2; }
    build_spf(a.N + a.kmax + 2);
    run_samek(a);
  } else if (mode == "cross") {
    if (a.K < 3) { std::fprintf(stderr, "bad K\n"); return 2; }
    build_spf(a.N + a.K + 2);
    run_cross(a);
  } else if (mode == "probe") {
    build_spf(a.N + a.kmax + 2);
    run_probe(a);
  } else {
    std::fprintf(stderr, "unknown mode %s\n", mode.c_str());
    return 2;
  }
  return 0;
}
