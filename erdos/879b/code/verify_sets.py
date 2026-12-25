import math
import os
import sys
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from verify_exact import a186736_exact, fast

errors = 0
for n in [1, 2, 5, 8, 10, 30, 51, 100, 200, 500]:
    t = time.time()
    val, S = a186736_exact(n)
    dt = time.time() - t
    pw = all(math.gcd(a, b) == 1 for i, a in enumerate(S) for b in S[i + 1 :])
    fv = fast(n)
    print(
        f"n={n}: G_python={val} G_fast={fv} match={val == fv} "
        f"set_size={len(S)} pairwise={pw} max={max(S) if S else None} "
        f"sum_check={sum(S) == val} time={dt:.4f}s"
    )
    if not pw or sum(S) != val or val != fv:
        print("  SET:", S)
        errors += 1

if errors:
    print("SET_CHECKS_FAILED", errors)
    sys.exit(1)
print("ALL_SET_CHECKS_PASSED")
