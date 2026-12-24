#!/bin/bash
set -e
cd "$(dirname "$0")"
g++ -O2 -march=native -std=c++17 code/census.cpp -o /tmp/opencode/676/census_check
/tmp/opencode/676/census_check 1000000
g++ -O2 -march=native -std=c++17 code/verify_simple.cpp -o /tmp/opencode/676/verify_simple_check
/tmp/opencode/676/verify_simple_check 1000000
echo "Expected: 83813 for both"