#!/usr/bin/env bash
# Reproduce the bounded search reported in MINI-INFORME.md.
# Run from erdos/7/.  Nothing outside this directory is touched.
# Beware: z3 can overshoot its nominal timeout on hard instances, so some
# steps take far longer than their timeout suggests.
set -euo pipefail

# 0. self-tests (solver / verifier / encodings)
python3 src/oddcover.py selftest
python3 src/validate.py

# 1. exact bitset sweeps (small lcm)
python3 src/oddcover.py search --M 21 --nodes 200000 --time 30 \
    --out out/search_M21_Kinf.json > out/search_M21_Kinf.log
python3 src/oddcover.py search --M 33 --Lmax 2000000 --nodes 200000 --time 20 \
    --out out/search_M33_L2e6.json > out/search_M33_L2e6.log
python3 src/oddcover.py search --M 45 --K 12 --Lmax 2000000 --min_k 11 \
    --nodes 200000 --time 30 --out out/bitset_M45_k1112.json \
    > out/bitset_M45_k1112.log

# 2. inclusion-exclusion sweeps (any lcm), sharded
for i in 0 1 2 3; do
  python3 src/search_ie.py --M 33 --timeout_ms 5000 --shard $i --shards 4 \
      --out out/ie_M33_s$i.jsonl > out/ie_M33_s$i.log 2>&1
done
for i in 0 1 2 3; do
  python3 src/search_ie.py --M 45 --K 12 --Lmax 2000000 --min_k 11 \
      --timeout_ms 5000 --shard $i --shards 4 \
      --out out/ie_M45_k1112_s$i.jsonl > out/ie_M45_k1112_s$i.log 2>&1
done
for i in 0 1 2 3 4 5 6 7; do
  python3 src/search_ie.py --M 45 --K 10 --timeout_ms 5000 --shard $i --shards 8 \
      --out out/ie_M45_K10_s$i.jsonl > out/ie_M45_K10_s$i.log 2>&1
done

# 3. re-attack the timeouts with longer budgets (M=33 family)
for i in 0 1 2 3 4 5 6 7; do
  python3 src/resolve_unknowns.py --in 'out/ie_M33_s*.jsonl' \
      --min_lcm 2000001 --timeout_ms 60000 --shard $i --shards 8 \
      --out out/ie_M33_deep_s$i.jsonl > out/ie_M33_deep_s$i.log 2>&1
done
for i in 0 1 2 3 4 5 6 7; do
  python3 src/resolve_unknowns.py --in 'out/ie_M33_deep_s*.jsonl' \
      --timeout_ms 600000 --shard $i --shards 8 \
      --out out/ie_M33_deep2_s$i.jsonl > out/ie_M33_deep2_s$i.log 2>&1
done
# M=45, k <= 10: re-attack the timeouts
for i in 0 1 2 3 4 5 6 7; do
  python3 src/resolve_unknowns.py --in 'out/ie_M45_K10_s*.jsonl' \
      --timeout_ms 60000 --shard $i --shards 8 \
      --out out/ie_M45_K10_deep_s$i.jsonl > out/ie_M45_K10_deep_s$i.log 2>&1
done

# 4. independent checks of counts and results
python3 src/certify.py
