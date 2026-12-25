#!/usr/bin/env bash
set -u
OUT="${1:-logs/frontier_fetch.txt}"
: > "$OUT"
URLS=(
  "https://erdosproblemaday.com/problem/319"
  "https://erdosproblemaday.com/submission/gnhgrk"
  "https://erdosproblemaday.com/submission/6prmya"
  "https://oeis.org/A402839"
  "https://oeis.org/A402839/b402839.txt"
  "https://mathmining.xyz"
  "https://raw.githubusercontent.com/jcorrochanoj/erdos-problems/main/erdos-319/README.md"
  "https://raw.githubusercontent.com/jcorrochanoj/erdos-problems/main/erdos-319/results/a_72_107.csv"
  "https://raw.githubusercontent.com/jcorrochanoj/erdos-problems/main/erdos-319/results/witnesses/N_105.json"
)
echo "Fetch date (UTC): $(date -u +%Y-%m-%dT%H:%M:%SZ)" >> "$OUT"
for u in "${URLS[@]}"; do
  fn="/tmp/opencode/319/fetch_$(echo "$u" | sha256sum | cut -c1-16).tmp"
  code=$(curl -L -sS -o "$fn" -w '%{http_code}' "$u" || echo ERR)
  bytes=$(wc -c < "$fn" 2>/dev/null || echo 0)
  hash=$(sha256sum "$fn" 2>/dev/null | cut -d' ' -f1 || echo NA)
  echo "URL: $u" >> "$OUT"
  echo "  HTTP: $code  bytes: $bytes  sha256: $hash" >> "$OUT"
done
