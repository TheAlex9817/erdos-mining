#!/usr/bin/env python3
"""Run verify_n7 on the profiles given on the command line."""
import sys
import verify_n7 as V

for arg in sys.argv[1:]:
    p = tuple(int(t) for t in arg.split(","))
    r = V.run_profile(p)
    print(V.fmt(r))
    for c, stt, info in r["open"]:
        print("    OPEN", stt, c, info)
    sys.stdout.flush()
