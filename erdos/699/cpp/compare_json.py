#!/usr/bin/env python3
"""Compare two search699 JSON outputs on selected keys (default: domain
total and exact counterexample list).  Used by run_tests.sh."""
import json
import sys

a = json.load(open(sys.argv[1]))
b = json.load(open(sys.argv[2]))
keys = (sys.argv[3].split(",") if len(sys.argv) > 3
        else ["triples_total", "counterexamples"])
ok = True
for k in keys:
    if a.get(k) != b.get(k):
        ok = False
        print(f"DIFF {k}: {a.get(k)} != {b.get(k)}")
print(("SAME   " if ok else "DIFFER ") + " ".join(keys) +
      f"  [{sys.argv[1]} vs {sys.argv[2]}]")
sys.exit(0 if ok else 1)
