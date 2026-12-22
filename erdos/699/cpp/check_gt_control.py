#!/usr/bin/env python3
"""The p>i control must find exactly the four known counterexamples with
j <= 100 (README.md section 5), with their exact gcd values."""
import json
import sys

d = json.load(open(sys.argv[1] if len(sys.argv) > 1
                   else "logs/cy_cross_J100_gt.json"))
want = [(10, 3, 5, "12"), (16, 2, 6, "8"), (28, 3, 14, "36"),
        (28, 5, 14, "1080")]
got = [(c["n"], c["i"], c["j"], c["g"]) for c in d["counterexamples"]]
ok = got == want
print(("OK   " if ok else "FAIL ") + f"gt control counterexamples: {got}")
sys.exit(0 if ok else 1)
