#!/usr/bin/env bash
# Fetch the 2026-12-25 frontier pages and record HTTP status, byte count, SHA-256.
set -u
OUT="${1:-logs/frontier_fetch.txt}"
: > "$OUT"
URLS=(
  "https://erdosproblemaday.com/problem/1109"
  "https://erdosproblemaday.com/day/1109-squarefree-sumset"
  "https://erdosproblemaday.com/submission/qtekna"
  "https://erdosproblemaday.com/submission/htpmhe"
  "https://erdosproblemaday.com/submission/tiw6gy"
  "https://erdosproblemaday.com/submission/a9nfdd"
  "https://erdosproblemaday.com/submission/syz433"
  "https://erdosproblemaday.com/submission/2wvfme"
  "https://raw.githubusercontent.com/rolottr/erdos-1109-squarefree-records/main/data/witnesses.json"
  "https://raw.githubusercontent.com/rolottr/erdos-1109-squarefree-records/main/README.md"
  "https://oeis.org/A392164"
  "https://oeis.org/A392165"
)
echo "Fetch date (UTC): $(date -u +%Y-%m-%dT%H:%M:%SZ)" >> "$OUT"
for u in "${URLS[@]}"; do
  tmp="/tmp/opencode/1109/fetch_$(echo "$u" | sha256sum | cut -c1-16).tmp"
  code=$(curl -L -sS -o "$tmp" -w '%{http_code}' "$u" || echo ERR)
  bytes=$(wc -c < "$tmp" 2>/dev/null || echo 0)
  hash=$(sha256sum "$tmp" 2>/dev/null | cut -d' ' -f1 || echo NA)
  echo "URL: $u" >> "$OUT"
  echo "  HTTP: $code  bytes: $bytes  sha256: $hash" >> "$OUT"
done
