#!/bin/sh
# Reproduction script for Erdos #791 package.
# Runs single-threaded under nice -n 10; all scratch files go to /tmp/opencode/791.
set -eu
cd "$(dirname "$0")/.."
mkdir -p /tmp/opencode/791/work
nice -n 10 python3 code/reconstruct_bases.py
gcc -O3 -march=native -o /tmp/opencode/791/work/exact_dfs code/exact_dfs.c
# Fast independent check of the exact table and all shipped witnesses.
nice -n 10 python3 code/verify_independent.py
# Optional small exhaustive search (m=13,14 take a few minutes total):
# nice -n 10 /tmp/opencode/791/work/exact_dfs 14 72
# nice -n 10 /tmp/opencode/791/work/exact_dfs 14 73
echo "run_all complete"
