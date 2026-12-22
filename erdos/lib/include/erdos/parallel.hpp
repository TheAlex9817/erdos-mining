// parallel.hpp -- deterministic std::thread case sweeps (no dependencies).
//
// Results are always stored at the input index, so the output vector is
// identical for any thread count. Only the scheduling differs. Node counters
// are accumulated per case and summed in index order, so they are
// deterministic too. Exceptions thrown by the worker are captured and
// rethrown on the calling thread after all workers join.
#pragma once

#include <algorithm>
#include <atomic>
#include <cstddef>
#include <cstdint>
#include <exception>
#include <limits>
#include <stdexcept>
#include <thread>
#include <utility>
#include <vector>

namespace erdos {

enum class Partition { kRoundRobin, kContiguous };

// Contiguous block `part` of [0, total) when split into `parts` blocks.
// The blocks are disjoint and cover [0, total) exactly once.
inline std::pair<std::size_t, std::size_t> partition_bounds(std::size_t total,
                                                           unsigned parts,
                                                           unsigned part) {
  if (parts == 0) throw std::invalid_argument("partition_bounds: parts == 0");
  if (part >= parts) throw std::out_of_range("partition_bounds: part >= parts");
  const std::size_t base = total / parts;
  const std::size_t rem = total % parts;
  const std::size_t p = part;
  const std::size_t begin = p * base + std::min(p, rem);
  const std::size_t len = base + (p < rem ? 1 : 0);
  return {begin, begin + len};
}

// Result of one case plus the number of search nodes it visited.
template <class R>
struct NodeResult {
  R value{};
  std::uint64_t nodes = 0;
};

struct WorkCounters {
  std::uint64_t cases = 0;
  std::uint64_t nodes = 0;
};

template <class R>
struct SweepOutput {
  std::vector<R> results;
  WorkCounters counters;
};

namespace detail {

inline unsigned clamp_threads(unsigned threads, std::size_t work) {
  if (work == 0) return 1;
  const unsigned cap = threads == 0 ? 1 : threads;
  const unsigned items = static_cast<unsigned>(std::min<std::size_t>(
      work, static_cast<std::size_t>(std::numeric_limits<unsigned>::max())));
  return std::max(1u, std::min(cap, items));
}

// Runs body(part) for part in [0, parts). Part 0 runs on the caller thread.
template <class Body>
void run_parts(unsigned parts, Body body) {
  std::vector<std::exception_ptr> errors(parts);
  auto guarded = [&](unsigned part) {
    try {
      body(part);
    } catch (...) {
      errors[part] = std::current_exception();
    }
  };
  std::vector<std::thread> pool;
  pool.reserve(parts > 0 ? parts - 1 : 0);
  for (unsigned p = 1; p < parts; ++p) pool.emplace_back(guarded, p);
  guarded(0);
  for (auto& t : pool) t.join();
  for (const auto& e : errors)
    if (e) std::rethrow_exception(e);
}

}  // namespace detail

// Applies fn(case, index) to every case. Output is indexed like the input.
template <class Case, class Fn>
auto parallel_map_ordered(const std::vector<Case>& cases, unsigned threads, Fn fn,
                          Partition policy = Partition::kRoundRobin)
    -> std::vector<decltype(fn(std::declval<const Case&>(), std::size_t{0}))> {
  using Result = decltype(fn(std::declval<const Case&>(), std::size_t{0}));
  std::vector<Result> out(cases.size());
  const unsigned parts = detail::clamp_threads(threads, cases.size());
  detail::run_parts(parts, [&](unsigned part) {
    if (policy == Partition::kRoundRobin) {
      for (std::size_t i = part; i < cases.size(); i += parts) out[i] = fn(cases[i], i);
    } else {
      const auto bounds = partition_bounds(cases.size(), parts, part);
      for (std::size_t i = bounds.first; i < bounds.second; ++i) out[i] = fn(cases[i], i);
    }
  });
  return out;
}

// Like parallel_map_ordered, but fn returns NodeResult<R>: the node counts are
// summed deterministically alongside the ordered results.
template <class Case, class Fn>
auto parallel_sweep(const std::vector<Case>& cases, unsigned threads, Fn fn,
                    Partition policy = Partition::kRoundRobin)
    -> SweepOutput<decltype(fn(std::declval<const Case&>(), std::size_t{0}).value)> {
  using R = decltype(fn(std::declval<const Case&>(), std::size_t{0}).value);
  std::vector<R> values(cases.size());
  std::vector<std::uint64_t> nodes(cases.size(), 0);
  const unsigned parts = detail::clamp_threads(threads, cases.size());
  detail::run_parts(parts, [&](unsigned part) {
    const auto work = [&](std::size_t i) {
      NodeResult<R> r = fn(cases[i], i);
      values[i] = std::move(r.value);
      nodes[i] = r.nodes;
    };
    if (policy == Partition::kRoundRobin) {
      for (std::size_t i = part; i < cases.size(); i += parts) work(i);
    } else {
      const auto bounds = partition_bounds(cases.size(), parts, part);
      for (std::size_t i = bounds.first; i < bounds.second; ++i) work(i);
    }
  });
  SweepOutput<R> out;
  out.results = std::move(values);
  out.counters.cases = cases.size();
  for (const std::uint64_t v : nodes) out.counters.nodes += v;
  return out;
}

// Dynamic work stealing over [0, count). fn must write only its own index for
// the result to stay deterministic.
template <class Fn>
void parallel_for(std::size_t count, unsigned threads, Fn fn) {
  const unsigned parts = detail::clamp_threads(threads, count);
  std::atomic<std::size_t> next{0};
  detail::run_parts(parts, [&](unsigned) {
    for (;;) {
      const std::size_t i = next.fetch_add(1, std::memory_order_relaxed);
      if (i >= count) return;
      fn(i);
    }
  });
}

}  // namespace erdos
