#pragma once

#include <cstdio>
#include <string>

namespace test {

inline int& failures() {
  static int count = 0;
  return count;
}

inline void fail(const char* file, int line, const std::string& what) {
  std::printf("FAIL %s:%d: %s\n", file, line, what.c_str());
  ++failures();
}

inline int finish(const char* name) {
  if (failures() == 0) {
    std::printf("PASS %s\n", name);
    return 0;
  }
  std::printf("FAILED %s: %d check(s)\n", name, failures());
  return 1;
}

}  // namespace test

#define CHECK(cond) \
  do { \
    if (!(cond)) test::fail(__FILE__, __LINE__, #cond); \
  } while (0)

#define CHECK_EQ(a, b) \
  do { \
    if (!((a) == (b))) test::fail(__FILE__, __LINE__, std::string(#a " == " #b)); \
  } while (0)

#define CHECK_THROW(stmt, exception_type) \
  do { \
    bool caught_ = false; \
    try { \
      stmt; \
    } catch (const exception_type&) { \
      caught_ = true; \
    } catch (...) { \
    } \
    if (!caught_) test::fail(__FILE__, __LINE__, #stmt " did not throw " #exception_type); \
  } while (0)
