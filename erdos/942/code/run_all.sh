#!/usr/bin/env bash
# Reproduce the Erdos #942 package computations (single-threaded, nice -n 10).
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p logs results
g++ -O3 -march=native -funroll-loops -o code/h942 code/h942.cpp -lm
g++ -O3 -march=native -funroll-loops -o code/window_exact code/window_exact.cpp -lm
nice -n 10 python3 code/check_sources.py > logs/source_checks.txt
nice -n 10 ./code/h942 1 10000000001 100000000 10 --fnv --sha \
  > logs/run_full_1e10.stdout.txt 2> logs/run_full_1e10.stderr.txt
nice -n 10 ./code/h942 1000000000000 1010000000000 100000000 10 \
  > logs/run_extension_1e10.stdout.txt 2> logs/run_extension_1e10.stderr.txt
nice -n 10 ./code/h942 1 200001 200000 10 > results/small_200k_main.txt
: > logs/window_exact_single_records.txt
for n in 524827 180469424 472532614 78102676912 269215142454; do
  nice -n 10 ./code/window_exact --single "$n" >> logs/window_exact_single_records.txt
done
nice -n 10 ./code/window_exact --single 269215142454 \
  > logs/window_exact_single_269215142454.txt
nice -n 10 python3 code/make_results.py
nice -n 10 python3 independent/verify.py > logs/verify.log
