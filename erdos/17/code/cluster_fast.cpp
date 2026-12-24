// Exact classification of cluster primes <= X (Erdos problem #17 / OEIS A038133, A038134).
//
// Definition: an odd prime p is a cluster prime iff every even positive n <= p-3
// equals q1 - q2 for odd primes q2 < q1 <= p.
//
// Key identity: let g(n) = min { q1 : q1 and q1 - n are odd primes, q1 - n >= 3 }.
// Then n is representable with primes <= p iff g(n) <= p.  Defining
// H(p) = max { g(n) : even n, 2 <= n <= p-3 }, p is a cluster prime iff H(p) <= p.
// H(p) is nondecreasing in p, so one forward pass suffices.  g(n) is found by
// scanning odd primes q2 in increasing order and testing primality of q2 + n
// with an odd-only bitset sieve.
//
// Build: g++ -O3 -march=native -pthread -o cluster_fast cluster_fast.cpp

#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>

using u32 = uint32_t;
using u64 = uint64_t;

struct OddSieve {
  u64 X;              // upper bound (inclusive)
  u64 N;              // count of odd integers in [3, X]: k <-> 2k+3
  std::vector<u64> bits;
  std::vector<u32> prime_idx;  // k for odd primes 2k+3

  explicit OddSieve(u64 X_) : X(X_), N((X_ - 1) / 2) {
    bits.assign((N + 63) / 64, ~0ULL);
    for (u64 q = 3; q * q <= X; q += 2) {
      u64 kq = (q - 3) / 2;
      if (!is_p(kq)) continue;
      for (u64 v = q * q; v <= X; v += 2 * q) {
        u64 k = (v - 3) / 2;
        bits[k >> 6] &= ~(1ULL << (k & 63));
      }
    }
    prime_idx.reserve(static_cast<size_t>(N / 10));
    for (u64 k = 0; k < N; ++k) {
      if (is_p(k)) prime_idx.push_back(static_cast<u32>(k));
    }
  }

  inline bool is_p(u64 k) const {
    return (bits[k >> 6] >> (k & 63)) & 1ULL;
  }
};

// g(2m) = smallest prime q1 = 2(iq+m)+3 with iq in prime_idx and q1 <= X.
// Returns 0 if no such q1 exists (represented as +infinity for H).
static inline u64 min_witness(const OddSieve& sv, u64 m) {
  const u64 max_iq_plus_m = sv.N - 1;
  const u32* idx = sv.prime_idx.data();
  const size_t nidx = sv.prime_idx.size();
  for (size_t t = 0; t < nidx; ++t) {
    u64 kq = idx[t];
    if (kq > max_iq_plus_m - m) return 0;  // q1 = 2(kq+m)+3 would exceed X
    if (sv.is_p(kq + m)) return 2 * (kq + m) + 3;
  }
  return 0;
}

int main(int argc, char** argv) {
  if (argc < 2) {
    std::cerr << "usage: cluster_fast X [outdir]\n";
    return 2;
  }
  u64 X = std::stoull(argv[1]);
  std::string outdir = (argc >= 3) ? argv[2] : ".";
  if (X < 5 || (X & 1) == 0) {
    std::cerr << "X must be an odd integer >= 5\n";
    return 2;
  }

  auto t0 = std::chrono::steady_clock::now();
  OddSieve sv(X);
  auto t1 = std::chrono::steady_clock::now();

  std::ofstream f_cl(outdir + "/cluster_primes.txt");
  std::ofstream f_nc(outdir + "/noncluster_primes.txt");
  std::ofstream f_cp(outdir + "/checkpoints.csv");
  std::ofstream f_rec(outdir + "/witness_records.txt");
  if (!f_cl || !f_nc || !f_cp || !f_rec) {
    std::cerr << "cannot open output files in " << outdir << "\n";
    return 1;
  }
  f_cp << "X,pi_odd,cluster,noncluster,H_max_g,smallest_missing_even\n";

  u64 H = 0;            // max g(n) over even n <= p-3 processed so far
  u64 mnext = 1;        // next even n = 2*mnext to fold into H
  u64 n_cluster = 0, n_noncluster = 0;
  u64 rec_g = 0;        // largest g(n) seen (record tracking)
  u64 rec_n = 0;

  // Checkpoints at all powers of 10 <= X.
  u64 next_pow10 = 10;

  auto checkpoint = [&](u64 x) {
    // smallest even n not yet represented with primes <= x, i.e. first n with g(n) > x
    u64 first_missing = 0;
    for (u64 m = 1; 2 * m <= x - 3 && m < sv.N; ++m) {
      u64 g = min_witness(sv, m);
      if (g == 0 || g > x) { first_missing = 2 * m; break; }
    }
    f_cp << x << ',' << (n_cluster + n_noncluster) << ',' << n_cluster << ','
         << n_noncluster << ',';
    if (H == ~0ULL) f_cp << "INF";
    else f_cp << H;
    f_cp << ',' << first_missing << '\n';
  };

  for (u64 k = 0; k < sv.N; ++k) {
    u64 p = 2 * k + 3;
    // n <= p-3 = 2k  =>  m <= k
    while (mnext <= k) {
      u64 g = min_witness(sv, mnext);
      if (g == 0) H = ~0ULL;
      else if (g > H) H = g;
      if (g > rec_g) {
        rec_g = g;
        rec_n = 2 * mnext;
        f_rec << rec_n << ' ' << g << ' ' << (g - rec_n) << '\n';
      }
      ++mnext;
    }
    bool is_prime = sv.is_p(k);
    if (is_prime) {
      if (H <= p) {
        ++n_cluster;
        f_cl << p << '\n';
      } else {
        ++n_noncluster;
        f_nc << p << '\n';
      }
    }
    if (p == next_pow10 - 1 || p >= next_pow10) {
      checkpoint(next_pow10);
      next_pow10 *= 10;
    }
  }
  checkpoint(X);

  auto t2 = std::chrono::steady_clock::now();
  std::cerr << "X=" << X << " sieve=" << std::chrono::duration<double>(t1 - t0).count()
            << "s total=" << std::chrono::duration<double>(t2 - t0).count()
            << "s cluster=" << n_cluster << " noncluster=" << n_noncluster
            << " H=" << H << " record_g=" << rec_g << " at n=" << rec_n << "\n";
  return 0;
}
