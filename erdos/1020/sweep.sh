#!/bin/sh
# exact shifted search, one line per instance; "not finished" = UNKNOWN
cd "$(dirname "$0")"
run() { echo "== $*"; timeout 900 ./emc_exact "$@" || echo "not finished (timeout or node limit)"; }
run 10 5 2 10000000000
run 11 5 2 10000000000
run 12 5 2 10000000000
run 12 4 3 10000000000
run 13 4 3 10000000000
