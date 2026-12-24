#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p /tmp/opencode/371
# 1. Reproduce all 1000 documented A070089 terms
LIST=1 ./code/lpf_sieve 2000 > /tmp/opencode/371/v_list.txt 2>/tmp/opencode/371/v_log.txt
grep -E '^[0-9]+$' /tmp/opencode/371/v_list.txt > /tmp/opencode/371/v_terms.txt
curl -sS -L https://oeis.org/A070089/b070089.txt -o /tmp/opencode/371/v_bfile.txt
awk 'NF==2{print $2}' /tmp/opencode/371/v_bfile.txt > /tmp/opencode/371/v_bterms.txt
nb=$(wc -l < /tmp/opencode/371/v_bterms.txt)
diff <(head -n "$nb" /tmp/opencode/371/v_terms.txt) /tmp/opencode/371/v_bterms.txt && echo "OK: all documented terms reproduced ($nb terms)"
# 2. Checkpoints up to 1e9
./code/lpf_sieve 1000000000 > /tmp/opencode/371/v_counts.txt 2>&1
grep -E 'checkpoint|X=' /tmp/opencode/371/v_counts.txt
