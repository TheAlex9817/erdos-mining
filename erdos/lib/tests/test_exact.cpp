#include <erdos/exact.hpp>

#include "check.hpp"

#include <stdexcept>
#include <string>

using erdos::i128;
using erdos::Interval;
using erdos::Rational;
using erdos::kI128Max;
using erdos::kI128Min;

int main() {
  {
    const Rational a(1, 2), b(1, 3);
    CHECK(a + b == Rational(5, 6));
    CHECK(a - b == Rational(1, 6));
    CHECK(a * b == Rational(1, 6));
    CHECK(a / b == Rational(3, 2));
    CHECK(Rational(2, 4) == Rational(1, 2));
    CHECK(Rational(-1, 2) == Rational(1, -2));
    CHECK(Rational(1, 3) < Rational(1, 2));
    CHECK(Rational(-1, 2) < Rational(1, 3));
    CHECK(Rational(1, 2) > Rational(-1, 3));
    CHECK(Rational(3, 1).is_integer());
    CHECK(Rational(0, -5).is_zero());
    CHECK(Rational(0, -5).denominator() == 1);
    CHECK(Rational(0, -5).sign() == 0);
    CHECK(Rational(-7, 3).sign() == -1);
  }
  {
    CHECK(Rational(7, 3).floor() == 2);
    CHECK(Rational(7, 3).ceil() == 3);
    CHECK(Rational(-7, 3).floor() == -3);
    CHECK(Rational(-7, 3).ceil() == -2);
    CHECK(Rational(6, 3).floor() == 2);
    CHECK(Rational(6, 3).ceil() == 2);
    CHECK(Rational(5, 2).round_half_even() == 2);
    CHECK(Rational(7, 2).round_half_even() == 4);
    CHECK(Rational(3, 2).round_half_even() == 2);
    CHECK(Rational(-5, 2).round_half_even() == -2);
    CHECK(Rational(-7, 2).round_half_even() == -4);
    CHECK(Rational(4, 3).round_half_even() == 1);
    CHECK(Rational(-4, 3).round_half_even() == -1);
  }
  {
    const char* values[] = {
        "0",
        "1",
        "-1",
        "123456789012345678901234567890123456789",
        "-170141183460469231731687303715884105727",
        "3/4",
        "-22/7",
        "170141183460469231731687303715884105727/3",
    };
    for (const char* s : values) {
      const Rational r = Rational::parse(s);
      CHECK(Rational::parse(r.to_string()) == r);
    }
    CHECK(erdos::to_string(erdos::parse_i128(
              "170141183460469231731687303715884105727")) ==
          "170141183460469231731687303715884105727");
    CHECK_THROW(erdos::parse_i128("170141183460469231731687303715884105728"),
                std::overflow_error);
    CHECK(erdos::parse_i128("-170141183460469231731687303715884105728") == kI128Min);
    CHECK(erdos::to_string(kI128Min) == "-170141183460469231731687303715884105728");
  }
  {
    i128 out = 0;
    CHECK(erdos::checked_add(1, 2, &out) && out == 3);
    CHECK(!erdos::checked_add(kI128Max, 1, &out));
    CHECK(!erdos::checked_mul(kI128Max, 2, &out));
    CHECK(erdos::checked_mul(i128(1) << 20, i128(1) << 20, &out) &&
          out == (i128(1) << 40));
    CHECK(!erdos::checked_neg(kI128Min, &out));
    CHECK(erdos::checked_neg(i128(5), &out) && out == -5);
  }
  {
    CHECK(erdos::gcd_i128(12, 18) == 6);
    CHECK(erdos::gcd_i128(-12, 18) == 6);
    CHECK(erdos::gcd_i128(0, 5) == 5);
    CHECK(erdos::gcd_i128(0, 0) == 0);
  }
  {
    CHECK_THROW(Rational(kI128Max, 1) + Rational(1), std::overflow_error);
    CHECK_THROW(Rational(1, 0), std::domain_error);
    CHECK_THROW(Rational(kI128Min, 1), std::overflow_error);
    CHECK_THROW(Rational(1, 2) / Rational(0), std::domain_error);
  }
  {
    const Interval iv = erdos::round_outward(Rational(7, 3), Rational(1, 2));
    CHECK(iv.lo == Rational(2));
    CHECK(iv.hi == Rational(5, 2));
    CHECK(iv.contains(Rational(7, 3)));
    CHECK(!iv.contains(Rational(5, 2) + Rational(1, 100)));
    CHECK(iv.width() == Rational(1, 2));
    CHECK(erdos::round_outward(Rational(3, 2), Rational(1, 2)).is_point());
    CHECK_THROW(erdos::round_outward(Rational(1), Rational(0)), std::invalid_argument);
  }
  {
    CHECK(erdos::floor_div(i128(7), i128(3)) == 2);
    CHECK(erdos::ceil_div(i128(7), i128(3)) == 3);
    CHECK(erdos::floor_div(i128(-7), i128(3)) == -3);
    CHECK(erdos::ceil_div(i128(-7), i128(3)) == -2);
    CHECK(erdos::floor_div(i128(7), i128(-3)) == -3);
    CHECK(erdos::ceil_div(i128(7), i128(-3)) == -2);
    CHECK_THROW(erdos::floor_div(i128(1), i128(0)), std::domain_error);
  }
  return test::finish("test_exact");
}
