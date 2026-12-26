#!/bin/bash
set -u
for k in $(seq 401 500); do
  echo "=== k=$k ===" >> logs/scan/run.log
  nice -n 10 ./code/scan1095 $k 120 >> logs/scan/run.log 2>> logs/scan/err.log
done
