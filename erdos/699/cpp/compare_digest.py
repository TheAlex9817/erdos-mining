#!/usr/bin/env python3
"""Compare a C++ search699 JSON with a reference Python search699 JSON:
every summary counter present in the reference and the exact rows digest
must match.  Used by run_tests.sh."""
import json
import sys

KEYS = ["J", "mult", "variant", "filters", "n_max", "triples_total",
        "checked", "pruned_P", "pruned_S", "pruned_I",
        "counterexample_count", "rows_digest_sha256"]

a = json.load(open(sys.argv[1]))
b = json.load(open(sys.argv[2]))
bad = [k for k in KEYS if k in b and a.get(k) != b.get(k)]
for k in bad:
    print(f"  DIFF {k}: cpp={a.get(k)!r} py={b.get(k)!r}")
print(("OK   " if not bad else "FAIL ") + f"{sys.argv[1]} == {sys.argv[2]}")
sys.exit(1 if bad else 0)
