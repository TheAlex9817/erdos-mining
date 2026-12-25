#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
g++ -O2 -std=c++17 -o code/compute code/compute.cpp
g++ -O2 -std=c++17 -o code/verify_indep code/verify_indep.cpp
cd results
nice -n 10 ../code/compute 10000000
nice -n 10 ../code/verify_indep 10000000 records.csv
cd ..
echo "OK"