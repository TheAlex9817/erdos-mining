#!/usr/bin/env bash
#
# run_all.sh -- reproduce every computation in erdos/151.
#
#   ./run_all.sh            full reproduction (about 5 minutes on 16 cores)
#   ./run_all.sh --h6       also the incomplete H = 6 search (hours)
#
# Requirements: gcc with OpenMP, nauty (geng, libnauty), python3.
# All binaries are rebuilt from source; no binary is checked in.
set -euo pipefail
cd "$(dirname "$0")/.."          # erdos/151

CC=${CC:-gcc}
CFLAGS="-O3 -march=native -Wall -Wextra"
NAUTY_INC=${NAUTY_INC:-/home/linuxbrew/.linuxbrew/include}
NAUTY_LIB=${NAUTY_LIB:-/home/linuxbrew/.linuxbrew/lib}
mkdir -p logs certificates

echo "== build"
$CC $CFLAGS -c code/tau.c -o code/tau.o
$CC $CFLAGS -o code/control code/control.c code/tau.o
$CC $CFLAGS -o code/measure code/measure.c code/tau.o
$CC $CFLAGS -o code/exhaust code/exhaust.c code/tau.o
$CC $CFLAGS -o code/hcheck code/hcheck.c code/tau.o
$CC $CFLAGS -o code/inv code/inv.c code/tau.o
$CC $CFLAGS -fopenmp -I"$NAUTY_INC" -o code/deepsearch code/deepsearch.c code/tau.o \
    -L"$NAUTY_LIB" -lnauty

echo "== control graphs"
code/control > logs/control.txt

echo "== exhaustive check of all graphs, n = 1..10 (geng)"
for n in 1 2 3 4 5 6 7 8 9 10; do
    geng -q "$n" | code/exhaust "$n" "certificates/extremal_n$n.g6" > "logs/exhaust_n$n.txt"
    head -2 "logs/exhaust_n$n.txt" | tr '\n' ' '; echo
done

echo "== exhaustive H(n), n = 3..13, over all triangle-free graphs (geng -t)"
for n in 1 2 3 4 5 6 7 8 9 10 11 12 13; do
    geng -tq "$n" | code/hcheck "$n" > "logs/hcheck_n$n.txt"
    tail -1 "logs/hcheck_n$n.txt"
done

echo "== hereditary search: tau(G) <= n - H(n) for all n <= 17"
code/deepsearch 1 3  > logs/deep_H1.log
code/deepsearch 2 5  > logs/deep_H2.log
code/deepsearch 3 8  > logs/deep_H3.log
code/deepsearch 4 13 > logs/deep_H4.log
code/deepsearch 5 17 > logs/deep_H5.log
for H in 1 2 3 4 5; do echo "H=$H: $(tail -1 logs/deep_H$H.log)"; done

echo "== independent Python reference (brute force)"
geng -q 7 | code/inv > logs/inv_n7.txt
geng -q 8 | code/inv > logs/inv_n8.txt
geng -q 9 | shuf -n 300 | code/inv > logs/inv_n9_sample.txt
geng -q 10 | shuf -n 300 | code/inv > logs/inv_n10_sample.txt
{
for f in inv_n7 inv_n8 inv_n9_sample inv_n10_sample; do
    echo -n "$f: "; python3 code/ref_tau.py --check "logs/$f.txt"
done
for pair in "4 7" "4 8" "5 7" "5 8"; do set -- $pair
    echo -n "deep H=$1 m=$2: "; geng -q "$2" | python3 code/ref_tau.py --deep "$1" /dev/stdin
done
for f in certificates/extremal_n*.g6; do
    echo -n "$f: "; python3 code/ref_tau.py --cert "$f"
done
echo -n "h_witnesses: "; python3 code/ref_tau.py --witness certificates/h_witnesses.txt
} 2>&1 | tee logs/python_reference.txt

if [ "${1:-}" = "--census11" ]; then
    echo "== complete census of all 1,018,997,864 graphs on 11 vertices (about an hour)"
    geng -q 11 | code/measure 5 6 7 > logs/census_n11.txt
fi

if [ "${1:-}" = "--h6" ]; then
    echo "== H = 6 search (incomplete by design; see README)"
    code/deepsearch 6 22 > logs/deep_H6_run1.log
fi

echo "== hashes"
( cd . && find body.txt links.txt README.md code certificates logs -type f ! -name '*.o' ! -name 'deepsearch' \
    ! -name 'control' ! -name 'measure' ! -name 'exhaust' ! -name 'hcheck' ! -name 'inv' \
    | sort | xargs sha256sum ) > hashes.txt
echo done
