#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
TMPDIR="$(pwd)/logs" export TMPDIR
mkdir -p logs
g++ -O3 -march=native -std=c++17 -o code/ulam_fast code/ulam_fast.cpp
g++ -O3 -march=native -std=c++17 -o code/audit      code/audit.cpp
g++ -O3 -march=native -std=c++17 -o code/direct     code/direct.cpp
g++ -O3 -march=native -std=c++17 -o verify          verify.cpp
echo "build OK"
