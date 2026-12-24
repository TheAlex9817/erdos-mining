// Independent verification of the 10^9 cluster-prime census.
// Uses deterministic Miller-Rabin (bases 2,3,5,7, valid for n < 3,474,749,660,383)
// rather than the sieve used by cluster_fast.cpp, so primality checks do not share
// implementation with the producer.
//
// Checks:
//  1. Structural: cluster_primes.txt and noncluster_primes.txt are strictly
//     increasing, disjoint, and their union is exactly the set of odd primes <= X
//     (verified by Miller-Rabin on every odd integer <= X).
//  2. For a deterministic sample of non-cluster primes p, find the smallest
//     missing even n = m(p) <= p-3 and prove with Miller-Rabin that NO pair of
//     odd primes q2 < q1 <= p has q1 - q2 = m(p) (exhaustive over all q2 <= p-m(p)).
//  3. For a deterministic sample of cluster primes p, verify with Miller-Rabin
//     that a window of the largest even n <= p-3 all have explicit prime-pair
//     witnesses <= p, and that the claimed minimal witness records are genuine
//     (q1, q2 prime; no smaller prime q2' gives a smaller q1).
//  4. OEIS b038133.txt / b038134.txt exact prefix comparison.
//
// Build: g++ -O3 -march=native -o verify_certificates verify_certificates.cpp

#include <algorithm>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <random>
#include <string>
#include <vector>

using u32 = uint32_t;
using u64 = uint64_t;

static inline u64 mul_mod(u64 a, u64 b, u64 m) { return (a * b) % m; }
static inline u64 pow_mod(u64 a, u64 d, u64 m) {
  u64 r = 1;
  while (d) {
    if (d & 1) r = mul_mod(r, a, m);
    a = mul_mod(a, a, m);
    d >>= 1;
  }
  return r;
}

// Deterministic for n < 3,474,749,660,383 with bases {2,3,5,7}.
static bool is_prime_mr(u64 n) {
  if (n < 2) return false;
  for (u64 p : {2ULL, 3ULL, 5ULL, 7ULL, 11ULL, 13ULL, 17ULL, 19ULL, 23ULL, 29ULL, 31ULL, 37ULL}) {
    if (n % p == 0) return n == p;
  }
  u64 d = n - 1, s = 0;
  while ((d & 1) == 0) { d >>= 1; ++s; }
  for (u64 a : {2ULL, 3ULL, 5ULL, 7ULL}) {
    if (a >= n) continue;
    u64 x = pow_mod(a, d, n);
    if (x == 1 || x == n - 1) continue;
    bool ok = false;
    for (u64 r = 1; r < s; ++r) {
      x = mul_mod(x, x, n);
      if (x == n - 1) { ok = true; break; }
    }
    if (!ok) return false;
  }
  return true;
}

// Minimal prime witness g(n) by Miller-Rabin over odd primes q2 ascending.
static u64 g_mr(u64 n, u64 X) {
  for (u64 q2 = 3; q2 + n <= X; q2 += 2) {
    if (is_prime_mr(q2) && is_prime_mr(q2 + n)) return q2 + n;
  }
  return 0;
}

int main(int argc, char** argv) {
  if (argc < 5) {
    std::cerr << "usage: verify_certificates X results_dir oeis_b038133 oeis_b038134\n";
    return 2;
  }
  u64 X = std::stoull(argv[1]);
  std::string dir = argv[2];
  std::string b133 = argv[3], b134 = argv[4];

  auto t0 = std::chrono::steady_clock::now();
  std::vector<u32> cl, nc;
  {
    std::ifstream f(dir + "/cluster_primes.txt");
    u32 v;
    while (f >> v) cl.push_back(v);
  }
  {
    std::ifstream f(dir + "/noncluster_primes.txt");
    u32 v;
    while (f >> v) nc.push_back(v);
  }
  std::cerr << "loaded cluster=" << cl.size() << " noncluster=" << nc.size() << "\n";

  // 1. Structural + full Miller-Rabin primality of every odd integer's classification.
  bool ok = true;
  auto check_sorted = [](const std::vector<u32>& v, const char* name) {
    for (size_t i = 1; i < v.size(); ++i)
      if (v[i] <= v[i - 1]) { std::cerr << "NOT STRICTLY INCREASING: " << name << " at " << i << "\n"; return false; }
    return true;
  };
  ok &= check_sorted(cl, "cluster");
  ok &= check_sorted(nc, "noncluster");
  size_t ic = 0, in = 0;
  u64 n_odd_primes = 0, n_cluster_mr = 0, n_noncluster_mr = 0;
  for (u64 p = 3; p <= X; p += 2) {
    bool want_cl = (ic < cl.size() && cl[ic] == p);
    bool want_nc = (in < nc.size() && nc[in] == p);
    if (want_cl && want_nc) { std::cerr << "DUPLICATE " << p << "\n"; ok = false; break; }
    bool is_p = is_prime_mr(p);
    if (is_p) {
      ++n_odd_primes;
      if (want_cl) { ++n_cluster_mr; ++ic; }
      else if (want_nc) { ++n_noncluster_mr; ++in; }
      else { std::cerr << "MISSING PRIME " << p << "\n"; ok = false; break; }
    } else {
      if (want_cl || want_nc) { std::cerr << "COMPOSITE IN LIST " << p << "\n"; ok = false; break; }
    }
  }
  if (ic != cl.size() || in != nc.size()) {
    std::cerr << "TRAILING ENTRIES\n"; ok = false;
  }
  std::cerr << "MR full classification: odd_primes=" << n_odd_primes
            << " cluster=" << n_cluster_mr << " noncluster=" << n_noncluster_mr
            << " ok=" << ok << "\n";

  // 2. OEIS prefix comparison.
  {
    std::ifstream f(b133);
    std::vector<u32> oeis;
    std::string line;
    while (std::getline(f, line)) {
      if (line.empty() || line[0] == '#') continue;
      u32 idx, val;
      if (sscanf(line.c_str(), "%u %u", &idx, &val) == 2) oeis.push_back(val);
    }
    bool match = oeis.size() <= nc.size() && std::equal(oeis.begin(), oeis.end(), nc.begin());
    std::cerr << "OEIS b038133 (" << oeis.size() << " terms up to " << oeis.back()
              << ") prefix match=" << match << "\n";
    ok &= match;
  }
  {
    std::ifstream f(b134);
    std::vector<u32> oeis;
    std::string line;
    while (std::getline(f, line)) {
      if (line.empty() || line[0] == '#') continue;
      u32 idx, val;
      if (sscanf(line.c_str(), "%u %u", &idx, &val) == 2) oeis.push_back(val);
    }
    bool match = oeis.size() <= cl.size() && std::equal(oeis.begin(), oeis.end(), cl.begin());
    std::cerr << "OEIS b038134 (" << oeis.size() << " terms up to " << oeis.back()
              << ") prefix match=" << match << "\n";
    ok &= match;
  }

  // 3. Sampled non-cluster primes: exhaustive Miller-Rabin proof that the
  //    smallest missing even n <= p-3 has NO prime-pair representation <= p.
  std::mt19937_64 rng(20261224ULL);
  const size_t S = 300;
  u64 missing_checked = 0, max_window = 0;
  for (size_t s = 0; s < S; ++s) {
    // stratified sample across the full list
    size_t idx = (s * nc.size() + nc.size() / (2 * S)) / S;
    u64 p = nc[idx];
    // Find the smallest even n in [max(2,p-4000), p-3] that has NO representation
    // n = q1 - q2 with odd primes q2 < q1 <= p, using Miller-Rabin exclusively.
    // This is a direct proof of failure by exhaustive search over q2 <= p - n.
    u64 found = 0;
    u64 lo = (p > 4003) ? p - 4000 : 2;
    for (u64 n = lo; n <= p - 3; n += 2) {
      bool represented = false;
      for (u64 q2 = 3; q2 <= p - n; q2 += 2) {
        if (is_prime_mr(q2) && is_prime_mr(n + q2)) { represented = true; break; }
      }
      if (!represented) { found = n; break; }
    }
    if (found == 0) { std::cerr << "no certificate found for noncluster " << p << "\n"; ok = false; continue; }
    ++missing_checked;
    max_window = std::max(max_window, p - found);
  }
  std::cerr << "MR noncluster certificates: " << missing_checked << " checked, max(p-n)=" << max_window << "\n";

  // 4. Sampled cluster primes: MR witnesses for the largest 200 even n <= p-3.
  u64 witness_checks = 0;
  for (size_t s = 0; s < S; ++s) {
    size_t idx = (s * cl.size() + cl.size() / (2 * S)) / S;
    u64 p = cl[idx];
    if (p < 500) continue;
    u64 lo = (p - 3 > 400) ? p - 403 : 2;
    for (u64 n = lo; n <= p - 3; n += 2) {
      u64 q1 = g_mr(n, p);
      if (q1 == 0 || q1 > p) { std::cerr << "BAD cluster witness p=" << p << " n=" << n << "\n"; ok = false; break; }
      ++witness_checks;
    }
  }
  std::cerr << "MR cluster witness checks (largest ~202 even n per sample): " << witness_checks << "\n";

  // 5. Sampled records from witness_records.txt: MR proof that q1 and q2 are
  //    prime and that q1 is minimal (no smaller prime pair for that n).
  {
    std::ifstream f(dir + "/witness_records.txt");
    std::vector<std::tuple<u64,u64,u64>> recs;
    u64 n, g, q2;
    while (f >> n >> g >> q2) {
      if (recs.size() < 64 || (rng() % 64 == 0)) {
        if (recs.size() < 4000) recs.emplace_back(n, g, q2);
      }
    }
    u64 rec_checked = 0;
    // pick ~100 spread across the vector
    for (size_t s = 0; s < 100 && !recs.empty(); ++s) {
      auto [rn, rg, rq2] = recs[(s * recs.size() + recs.size() / 200) / 100];
      if (!is_prime_mr(rg) || !is_prime_mr(rq2) || rg - rq2 != rn) {
        std::cerr << "BAD record " << rn << ' ' << rg << ' ' << rq2 << "\n"; ok = false; continue;
      }
      // minimality: no smaller q1 = q2' + rn prime with q2' prime < rq2
      bool minimal = true;
      for (u64 q = 3; q < rq2; q += 2) {
        if (is_prime_mr(q) && is_prime_mr(q + rn)) { minimal = false; break; }
      }
      if (!minimal) { std::cerr << "NON-MINIMAL record " << rn << ' ' << rg << "\n"; ok = false; }
      ++rec_checked;
    }
    std::cerr << "MR minimal-witness record checks: " << rec_checked << "\n";
  }

  auto t1 = std::chrono::steady_clock::now();
  std::cerr << "VERIFICATION " << (ok ? "PASS" : "FAIL")
            << " time=" << std::chrono::duration<double>(t1 - t0).count() << "s\n";
  return ok ? 0 : 1;
}
