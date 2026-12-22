#include <erdos/parallel.hpp>

#include "check.hpp"

#include <cstdint>
#include <stdexcept>
#include <vector>

int main() {
  {
    std::vector<int> cases;
    for (int i = 0; i < 1000; ++i) cases.push_back(i);
    const auto fn = [](const int& x, std::size_t) { return x * x; };
    const auto a = erdos::parallel_map_ordered(cases, 1, fn);
    const auto b = erdos::parallel_map_ordered(cases, 4, fn);
    const auto c = erdos::parallel_map_ordered(cases, 8, fn);
    CHECK(a == b);
    CHECK(a == c);
    CHECK(a.size() == cases.size());
    CHECK(a[999] == 999 * 999);
  }
  {
    std::vector<int> cases(100);
    for (int i = 0; i < 100; ++i) cases[i] = i;
    const auto fn = [](const int& x, std::size_t) { return x + 1; };
    const auto a = erdos::parallel_map_ordered(cases, 1, fn, erdos::Partition::kContiguous);
    const auto b = erdos::parallel_map_ordered(cases, 7, fn, erdos::Partition::kContiguous);
    CHECK(a == b);
  }
  {
    std::vector<int> cases;
    for (int i = 0; i < 500; ++i) cases.push_back(i);
    const auto fn = [](const int& x, std::size_t) {
      erdos::NodeResult<long long> r;
      r.value = 2LL * x;
      r.nodes = static_cast<std::uint64_t>(x % 13);
      return r;
    };
    const auto a = erdos::parallel_sweep(cases, 1, fn);
    const auto b = erdos::parallel_sweep(cases, 4, fn);
    CHECK(a.results == b.results);
    CHECK(a.counters.cases == 500);
    CHECK(b.counters.cases == 500);
    CHECK(a.counters.nodes == b.counters.nodes);
    std::uint64_t sum = 0;
    for (int i = 0; i < 500; ++i) sum += static_cast<std::uint64_t>(i % 13);
    CHECK(a.counters.nodes == sum);
  }
  {
    for (std::size_t total = 0; total <= 50; ++total) {
      for (unsigned parts = 1; parts <= 8; ++parts) {
        std::vector<int> cover(total, 0);
        for (unsigned p = 0; p < parts; ++p) {
          const auto bounds = erdos::partition_bounds(total, parts, p);
          CHECK(bounds.first <= bounds.second);
          for (std::size_t i = bounds.first; i < bounds.second; ++i) ++cover[i];
        }
        for (std::size_t i = 0; i < total; ++i) CHECK(cover[i] == 1);
      }
    }
    CHECK_THROW(erdos::partition_bounds(5, 0, 0), std::invalid_argument);
    CHECK_THROW(erdos::partition_bounds(5, 2, 2), std::out_of_range);
  }
  {
    std::vector<int> out(1000, 0);
    erdos::parallel_for(out.size(), 4, [&](std::size_t i) {
      out[i] = static_cast<int>(i * 3);
    });
    for (std::size_t i = 0; i < out.size(); ++i)
      CHECK(out[i] == static_cast<int>(i * 3));
  }
  {
    bool caught = false;
    try {
      erdos::parallel_for(100, 4, [](std::size_t i) {
        if (i == 17) throw std::runtime_error("boom");
      });
    } catch (const std::runtime_error&) {
      caught = true;
    }
    CHECK(caught);
  }
  {
    std::vector<int> empty;
    const auto r = erdos::parallel_map_ordered(
        empty, 4, [](const int& x, std::size_t) { return x; });
    CHECK(r.empty());
    const auto r1 = erdos::parallel_map_ordered(
        std::vector<int>{5}, 0, [](const int& x, std::size_t) { return x; });
    CHECK(r1.size() == 1 && r1[0] == 5);
  }
  return test::finish("test_parallel");
}
