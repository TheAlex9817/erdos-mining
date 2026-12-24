#!/bin/sh
set -eu
DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
GMP=$(ldconfig -p | awk '/libgmp\.so\.10/ {print $NF; exit}')
if [ -z "$GMP" ]; then echo "libgmp.so.10 not found" >&2; exit 1; fi
TMPDIR="${TMPDIR:-$HOME/.cache}" gcc -O3 -pthread -o "$DIR/census" "$DIR/census.c" "$GMP"
echo "built $DIR/census against $GMP"
