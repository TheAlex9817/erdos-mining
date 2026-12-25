#!/bin/sh
set -eu
cd "$(dirname "$0")"
gcc -O3 -march=native -funroll-loops -o census334 census334.c
