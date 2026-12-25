#!/usr/bin/env bash
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
TP="$HERE/third_party/PACE2019"
mkdir -p "$HERE/bin"
g++ -O3 -march=native -DNDEBUG -std=c++14 \
  -I"$TP/lib" -I"$TP/lib/mis" -I"$TP/lib/mis/kernel" \
  -I"$TP/extern/KaHIP/lib" \
  -I"$TP/extern/KaHIP/lib/data_structure" \
  -I"$TP/extern/KaHIP/lib/data_structure/priority_queues" \
  -I"$TP/extern/KaHIP/lib/tools" \
  "$HERE/bnr_main.cpp" \
  "$TP/lib/mis/kernel/branch_and_reduce_algorithm.cpp" \
  "$TP/lib/mis/kernel/modified.cpp" \
  -o "$HERE/bin/bnr"
echo "built $HERE/bin/bnr"
