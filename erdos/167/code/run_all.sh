#!/usr/bin/env bash
# Reproduce the Erdos #167 (Tuza) certified census.
#
# Requirements: g++, nauty's geng (graph6), Python 3; showg for the parser
# cross-check.  Usage:  THREADS=16 ./code/run_all.sh [outdir]
# The exact n = 11 step only treats the graphs that can attain tau = 2 nu
# (|C| = 2|P| in the sweep certificate), so the whole script stays cheap;
# SKIP_EXACT=1 runs only the certified sweep and the Python audit.
set -euo pipefail
cd "$(dirname "$0")/.."
OUT=${1:-out}
THREADS=${THREADS:-16}
CXX=${CXX:-g++}
mkdir -p "$OUT"

"$CXX" -O3 -march=native -std=c++17 -pthread -Wall -Wextra -Wpedantic \
    code/tuza_sweep.cpp -o "$OUT/tuza_sweep"

all_graphs() { for n in $(seq 1 "$1"); do geng -q "$n"; done; }

# 1) Certified sweep: every graph on n <= 11 vertices gets a packing P and a
#    cover C with |C| <= 2|P|.  Certificates are recorded for every graph
#    with |C| = 2|P| and for every 1,000,000-th graph of the stream.
all_graphs 11 | "$OUT/tuza_sweep" sweep --max-n 11 --threads "$THREADS" \
    --cert-every 1000000 --cert-file "$OUT/certs_n1_11.txt" \
    > "$OUT/census_sweep.txt"

if [ "${SKIP_EXACT:-0}" != 1 ]; then
    # 2) Exact (nu, tau) census for n <= 10 with every graph attaining
    #    tau = 2 nu listed.
    all_graphs 10 | "$OUT/tuza_sweep" exact --max-n 10 --threads "$THREADS" \
        --extremal-out "$OUT/extremal_n1_10.txt" \
        > "$OUT/census_exact_n1_10.txt"

    # 3) At n = 11, tau = 2 nu forces |C| = 2|P|, so exact treatment of the
    #    sweep's boundary graphs decides the complete extremal set.
    python3 code/select_candidates.py "$OUT/certs_n1_11.txt" \
        > "$OUT/candidates_n11.g6"
    "$OUT/tuza_sweep" exact --max-n 11 --threads "$THREADS" \
        --extremal-out "$OUT/extremal_n11.txt" \
        < "$OUT/candidates_n11.g6" > "$OUT/census_exact_n11_candidates.txt"

    cat "$OUT/extremal_n1_10.txt" "$OUT/extremal_n11.txt" \
        > "$OUT/extremal_n1_11.txt"
fi

# 4) Independent Python audit: a memoized definition-level solver on every
#    graph with n <= 9, plus certificate and parser checks.
all_graphs 9 | python3 code/verify_167.py exact --max-n 9 > "$OUT/audit_n1_9.txt"
python3 code/verify_167.py certs --file "$OUT/certs_n1_11.txt" \
    > "$OUT/audit_certs.txt"
python3 code/verify_167.py selftest > "$OUT/audit_selftest.txt"
python3 code/verify_167.py nauty-check --n 6 > "$OUT/audit_nauty_n6.txt"
python3 code/verify_167.py nauty-check --n 7 > "$OUT/audit_nauty_n7.txt"

echo "done: see $OUT/"
