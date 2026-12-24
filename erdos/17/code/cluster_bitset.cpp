// Independent brute-force verification of Erdos #17 cluster primes up to X.
// Implements the literal definition via incremental difference-coverage:
//   D[m] = 1 iff even difference 2m = q1 - q2 has occurred among odd primes <= p.
// When a new prime p arrives, all differences p - q (q odd prime < p) are added,
// then p is a cluster prime iff every even n <= p-3 (i.e. every m <= (p-3)/2)
// has D[m] = 1.  The smallest uncovered m is monotone nondecreasing, so the
// check costs one pointer walk.  No use of the minimal-witness (g(n)) identity.
//
// Build: g++ -O3 -march=native -o cluster_bitset cluster_bitset.cpp

#include <chrono>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>

using u32 = uint32_t;
using u64 = uint64_t;

int main(int argc, char** argv) {
  if (argc < 3) {
    std::cerr << "usage: cluster_bitset X outdir\n";
    return 2;
  }
  u32 X = static_cast<u32>(std::stoull(argv[1]));
  std::string dir = argv[2];
  if (X < 5 || (X & 1) == 0) return 2;

  auto t0 = std::chrono::steady_clock::now();
  std::vector<uint8_t> D((X >> 1) + 2, 0);  // D[m] for even difference 2m
  std::vector<u32> primes;
  primes.reserve(X / 10);
  std::ofstream f_cl(dir + "/bitset_cluster_primes.txt");
  std::ofstream f_nc(dir + "/bitset_noncluster_primes.txt");
  if (!f_cl || !f_nc) { std::cerr << "open failed\n"; return 1; }

  u64 cluster = 0, noncluster = 0;
  u64 pair_updates = 0;
  u32 missing_m = 1;  // smallest m >= 1 with D[m]==0 (n=2m)

  for (u32 p = 3; p <= X; p += 2) {
    bool is_p = true;
    for (u32 q : primes) {
      if (static_cast<u64>(q) * q > p) break;
      if (p % q == 0) { is_p = false; break; }
    }
    if (!is_p) continue;
    u32 pidx = p >> 1;  // p - q = 2*(pidx - (q>>1))
    for (u32 q : primes) D[pidx - (q >> 1)] = 1;
    pair_updates += primes.size();
    u32 max_m = (p - 3) >> 1;
    while (missing_m <= max_m && D[missing_m]) ++missing_m;
    if (missing_m > max_m) {
      ++cluster;
      f_cl << p << '\n';
    } else {
      ++noncluster;
      f_nc << p << '\n';
    }
    primes.push_back(p);
  }
  auto t1 = std::chrono::steady_clock::now();
  f_cl.close();
  f_nc.close();
  std::cerr << "bitset X=" << X << " pairs=" << pair_updates
            << " time=" << std::chrono::duration<double>(t1 - t0).count()
            << "s cluster=" << cluster << " noncluster=" << noncluster << "\n";
  return 0;
}
