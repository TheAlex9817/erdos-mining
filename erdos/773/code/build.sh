#!/bin/sh
set -eu
DIR=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
nice -n 10 gcc -O3 -std=c11 -Wall -Wextra -o "$DIR/code/sidon" "$DIR/code/sidon.c"
echo "built $DIR/code/sidon"
