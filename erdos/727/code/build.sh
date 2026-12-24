#!/bin/sh
set -e
cd "$(dirname "$0")/code"
g++ -O2 -std=c++17 -o search search.cpp
./search 1000000 ../results/all_k.txt