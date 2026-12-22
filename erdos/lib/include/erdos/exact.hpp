// exact.hpp -- exact rational arithmetic on 128-bit integers.
//
// No floating point is used. Values are limited to |num|, |den| <= 2^127-1;
// every operation is overflow-checked and throws std::overflow_error instead
// of silently wrapping. Rationals are always normalized: den > 0, gcd = 1.
#pragma once

#include <algorithm>
#include <cstddef>
#include <stdexcept>
#include <string>

namespace erdos {

#if defined(__SIZEOF_INT128__)
using i128 = __int128;
using u128 = unsigned __int128;
#else
#error "erdos::exact requires __int128 (g++/clang++ on a 64-bit target)"
#endif

namespace detail {

constexpr i128 kI128Max = static_cast<i128>((static_cast<u128>(1) << 127) - 1);
constexpr i128 kI128Min = -kI128Max - 1;

inline i128 safe_abs(i128 v) {
  if (v == kI128Min) throw std::overflow_error("i128 magnitude overflow");
  return v < 0 ? -v : v;
}

inline std::string i128_to_string(i128 v) {
  if (v == 0) return "0";
  const bool neg = v < 0;
  u128 m = neg ? static_cast<u128>(-(v + 1)) + 1 : static_cast<u128>(v);
  std::string s;
  while (m != 0) {
    s.push_back(static_cast<char>('0' + static_cast<int>(m % 10)));
    m /= 10;
  }
  if (neg) s.push_back('-');
  std::reverse(s.begin(), s.end());
  return s;
}

inline i128 parse_i128(const std::string& s) {
  std::size_t i = 0;
  bool neg = false;
  if (i < s.size() && (s[i] == '+' || s[i] == '-')) {
    neg = s[i] == '-';
    ++i;
  }
  if (i == s.size()) throw std::invalid_argument("parse_i128: no digits");
  u128 mag = 0;
  const u128 lim = static_cast<u128>(kI128Max) + (neg ? 1 : 0);
  for (; i < s.size(); ++i) {
    const char c = s[i];
    if (c < '0' || c > '9') throw std::invalid_argument("parse_i128: not a digit");
    const unsigned d = static_cast<unsigned>(c - '0');
    if (mag > (lim - d) / 10) throw std::overflow_error("parse_i128: out of range");
    mag = mag * 10 + d;
  }
  if (!neg) return static_cast<i128>(mag);
  if (mag == static_cast<u128>(kI128Max) + 1) return kI128Min;
  return -static_cast<i128>(mag);
}

}  // namespace detail

using detail::kI128Max;
using detail::kI128Min;

inline std::string to_string(i128 v) { return detail::i128_to_string(v); }
inline i128 parse_i128(const std::string& s) { return detail::parse_i128(s); }

// Checked 128-bit arithmetic: return false on overflow and leave *out alone.
inline bool checked_add(i128 a, i128 b, i128* out) { return !__builtin_add_overflow(a, b, out); }
inline bool checked_sub(i128 a, i128 b, i128* out) { return !__builtin_sub_overflow(a, b, out); }
inline bool checked_mul(i128 a, i128 b, i128* out) { return !__builtin_mul_overflow(a, b, out); }
inline bool checked_neg(i128 a, i128* out) {
  if (a == kI128Min) return false;
  *out = -a;
  return true;
}

inline i128 add_checked(i128 a, i128 b) {
  i128 r = 0;
  if (!checked_add(a, b, &r)) throw std::overflow_error("i128 addition overflow");
  return r;
}
inline i128 sub_checked(i128 a, i128 b) {
  i128 r = 0;
  if (!checked_sub(a, b, &r)) throw std::overflow_error("i128 subtraction overflow");
  return r;
}
inline i128 mul_checked(i128 a, i128 b) {
  i128 r = 0;
  if (!checked_mul(a, b, &r)) throw std::overflow_error("i128 multiplication overflow");
  return r;
}

// Non-negative gcd; arguments must not be kI128Min.
inline i128 gcd_i128(i128 a, i128 b) {
  a = detail::safe_abs(a);
  b = detail::safe_abs(b);
  while (b != 0) {
    const i128 t = a % b;
    a = b;
    b = t;
  }
  return a;
}

// Exact integer division rounding towards -infinity / +infinity.
inline i128 floor_div(i128 a, i128 b) {
  if (b == 0) throw std::domain_error("floor_div: zero divisor");
  if (a == kI128Min && b == -1) throw std::overflow_error("floor_div: overflow");
  i128 q = a / b;
  const i128 r = a % b;
  if (r != 0 && ((r < 0) != (b < 0))) --q;
  return q;
}
inline i128 ceil_div(i128 a, i128 b) {
  if (b == 0) throw std::domain_error("ceil_div: zero divisor");
  if (a == kI128Min && b == -1) throw std::overflow_error("ceil_div: overflow");
  i128 q = a / b;
  const i128 r = a % b;
  if (r != 0 && ((r < 0) == (b < 0))) ++q;
  return q;
}

// Exact reduced rational. |num|, |den| must fit in 127 bits.
class Rational {
 public:
  Rational() : num_(0), den_(1) {}
  Rational(i128 value) : num_(value), den_(1) { check_representable(num_, den_); }
  Rational(i128 num, i128 den) : num_(num), den_(den) { normalize(); }

  // "a" or "a/b" (decimal 128-bit integers, optionally signed).
  static Rational parse(const std::string& s) {
    const std::size_t slash = s.find('/');
    if (slash == std::string::npos) return Rational(parse_i128(s));
    return Rational(parse_i128(s.substr(0, slash)), parse_i128(s.substr(slash + 1)));
  }

  i128 numerator() const { return num_; }
  i128 denominator() const { return den_; }
  bool is_zero() const { return num_ == 0; }
  bool is_integer() const { return den_ == 1; }
  int sign() const { return num_ == 0 ? 0 : (num_ < 0 ? -1 : 1); }

  Rational operator-() const { return Rational(-num_, den_); }

  Rational& operator+=(const Rational& o) { return *this = *this + o; }
  Rational& operator-=(const Rational& o) { return *this = *this - o; }
  Rational& operator*=(const Rational& o) { return *this = *this * o; }
  Rational& operator/=(const Rational& o) { return *this = *this / o; }

  friend Rational operator+(const Rational& a, const Rational& b) {
    const i128 g = gcd_i128(a.den_, b.den_);
    const i128 da = a.den_ / g;
    const i128 db = b.den_ / g;
    const i128 den = mul_checked(da, b.den_);
    const i128 na = mul_checked(a.num_, db);
    const i128 nb = mul_checked(b.num_, da);
    return Rational(add_checked(na, nb), den);
  }
  friend Rational operator-(const Rational& a, const Rational& b) { return a + (-b); }
  friend Rational operator*(const Rational& a, const Rational& b) {
    const i128 g1 = gcd_i128(a.num_, b.den_);
    const i128 g2 = gcd_i128(b.num_, a.den_);
    const i128 num = mul_checked(a.num_ / g1, b.num_ / g2);
    const i128 den = mul_checked(a.den_ / g2, b.den_ / g1);
    return Rational(num, den);
  }
  friend Rational operator/(const Rational& a, const Rational& b) {
    if (b.num_ == 0) throw std::domain_error("Rational: division by zero");
    return a * Rational(b.den_, b.num_);
  }

  friend int compare(const Rational& a, const Rational& b) {
    const i128 g = gcd_i128(a.den_, b.den_);
    const i128 x = mul_checked(a.num_, b.den_ / g);
    const i128 y = mul_checked(b.num_, a.den_ / g);
    return (x > y) - (x < y);
  }
  friend bool operator==(const Rational& a, const Rational& b) { return compare(a, b) == 0; }
  friend bool operator!=(const Rational& a, const Rational& b) { return compare(a, b) != 0; }
  friend bool operator<(const Rational& a, const Rational& b) { return compare(a, b) < 0; }
  friend bool operator<=(const Rational& a, const Rational& b) { return compare(a, b) <= 0; }
  friend bool operator>(const Rational& a, const Rational& b) { return compare(a, b) > 0; }
  friend bool operator>=(const Rational& a, const Rational& b) { return compare(a, b) >= 0; }

  i128 floor() const {
    i128 q = num_ / den_;
    if (num_ % den_ != 0 && num_ < 0) --q;
    return q;
  }
  i128 ceil() const {
    i128 q = num_ / den_;
    if (num_ % den_ != 0 && num_ > 0) ++q;
    return q;
  }
  // Nearest integer, ties to even.
  i128 round_half_even() const {
    const i128 q = num_ / den_;
    const i128 r = num_ % den_;
    if (r == 0) return q;
    const i128 ar = r < 0 ? -r : r;
    const i128 rest = den_ - ar;
    if (ar < rest) return q;
    if (ar > rest) return add_checked(q, num_ < 0 ? -1 : 1);
    if (q % 2 == 0) return q;
    return add_checked(q, num_ < 0 ? -1 : 1);
  }

  std::string to_string() const {
    if (den_ == 1) return erdos::to_string(num_);
    return erdos::to_string(num_) + "/" + erdos::to_string(den_);
  }

 private:
  static void check_representable(i128 num, i128 den) {
    if (num == kI128Min || den == kI128Min)
      throw std::overflow_error("Rational: magnitude must fit in 127 bits");
    if (den == 0) throw std::domain_error("Rational: zero denominator");
  }
  void normalize() {
    check_representable(num_, den_);
    const i128 g = gcd_i128(num_, den_);
    if (g > 1) {
      num_ /= g;
      den_ /= g;
    }
    if (den_ < 0) {
      num_ = -num_;
      den_ = -den_;
    }
    if (num_ == 0) den_ = 1;
  }

  i128 num_;
  i128 den_;
};

// Closed rational interval [lo, hi].
struct Interval {
  Rational lo;
  Rational hi;
  bool contains(const Rational& x) const { return lo <= x && x <= hi; }
  bool is_point() const { return lo == hi; }
  Rational width() const { return hi - lo; }
};

// Smallest interval with quantum-grid endpoints containing x (quantum > 0).
// Exact outward rounding: lo = floor(x/q)*q, hi = ceil(x/q)*q.
inline Interval round_outward(const Rational& x, const Rational& quantum) {
  if (!(quantum > Rational(0)))
    throw std::invalid_argument("round_outward: quantum must be positive");
  const Rational q = x / quantum;
  return Interval{Rational(q.floor()) * quantum, Rational(q.ceil()) * quantum};
}

}  // namespace erdos
