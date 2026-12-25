#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p /tmp/opencode/450 results logs
g++ -O2 -std=c++17 -o /tmp/opencode/450/compute code/compute.cpp
nice -n 10 /tmp/opencode/450/compute results 9
nice -n 10 python3 verify.py
echo "reproduce.sh complete"
