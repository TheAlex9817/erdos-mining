#include <erdos/stats.hpp>

#include "check.hpp"

#include <cstdint>
#include <limits>

int main() {
  {
    erdos::Stats s;
    CHECK(s.empty());
    CHECK(s.to_json() == "{}");
    CHECK(s.to_json_pretty() == "{}");

    s.add("nodes", 10);
    s.add("nodes", 5);
    s.add("cases");
    s.set("caps", 2);
    CHECK(s.get("nodes") == 15);
    CHECK(s.get("cases") == 1);
    CHECK(s.get("missing") == 0);
    CHECK(s.has("caps"));
    CHECK(!s.has("missing"));
    CHECK(s.size() == 3);
    CHECK(s.total() == 18);
    CHECK(s.to_json() == "{\"caps\":2,\"cases\":1,\"nodes\":15}");
    CHECK(s.to_json_pretty() ==
          "{\n  \"caps\": 2,\n  \"cases\": 1,\n  \"nodes\": 15\n}");

    erdos::Stats t;
    t.add("nodes", 1);
    t.add("solutions", 3);
    s.merge(t);
    CHECK(s.get("nodes") == 16);
    CHECK(s.get("solutions") == 3);

    s.clear();
    CHECK(s.empty());
    CHECK(s.to_json() == "{}");
  }
  {
    // Deterministic key order and JSON escaping.
    erdos::Stats s;
    s.add("quote\"key", 1);
    s.add("back\\slash", 2);
    s.add("new\nline", 3);
    s.add("tab\tkey", 4);
    s.add("ctrl\x01", 5);
    CHECK(s.to_json() ==
          "{\"back\\\\slash\":2,\"ctrl\\u0001\":5,\"new\\nline\":3,"
          "\"quote\\\"key\":1,\"tab\\tkey\":4}");
  }
  {
    erdos::Stats s;
    s.set("max", std::numeric_limits<std::uint64_t>::max());
    CHECK(s.to_json() == "{\"max\":18446744073709551615}");
    erdos::Stats a;
    a.set("x", 1);
    erdos::Stats b;
    b.set("x", 2);
    a += b;
    CHECK(a.get("x") == 3);
  }
  {
    // Stopwatch is monotone and integer-valued.
    erdos::Stopwatch sw;
    const std::uint64_t first = sw.elapsed_us();
    const std::uint64_t second = sw.elapsed_us();
    CHECK(second >= first);
  }
  return test::finish("test_stats");
}
