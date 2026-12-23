#!/bin/sh
# Independent second implementation of the core checks, in awk, over the
# OEIS A000001 snapshot only (no Python, no GAP).  Run from erdos/1160:
#   sh code/independent_checks.sh
set -eu
cd "$(dirname "$0")/.."
F=data/oeis_A000001_b000001.txt

echo "# max of g(n) over 1 <= n <= 2^m (m = 0..10)"
for m in 0 1 2 3 4 5 6 7 8 9 10; do
  N=$((2 ** m))
  awk -v N="$N" -v m="$m" '
    $1 >= 1 && $1 <= N {
      if ($2 > mx)      { mx = $2; arg = $1; ties = 1 }
      else if ($2 == mx) { ties++ }
    }
    END { printf "m=%d N=%d max=%d argmax=%d ties=%d\n", m, N, mx, arg, ties }
  ' "$F"
done

echo "# sum of g(n) over 1 <= n < 2^m versus g(2^m)"
for m in 2 3 4 5 6 7 8 9 10; do
  N=$((2 ** m)); L=$((N - 1))
  awk -v N="$N" -v L="$L" -v m="$m" '
    $1 >= 1 && $1 <= L { s += $2 }
    $1 == N           { g = $2 }
    END { printf "m=%d sum(n<%d)=%d g(%d)=%d sum<=g:%s\n", m, N, s, N, g, (s <= g) ? "yes" : "no" }
  ' "$F"
done

echo "# negative control: the naive monotonicity claim g(n) <= g(2^floor(log2 n)) is FALSE"
awk '$1 == 16 || $1 == 24 || $1 == 32 || $1 == 48 { printf "g(%d)=%d\n", $1, $2 }' "$F"
