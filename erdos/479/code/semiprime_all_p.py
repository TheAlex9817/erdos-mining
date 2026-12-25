#!/usr/bin/env python3
"""General n = p*q semiprime search for Erdős #479 (p need not be prime).

For p >= 2 and prime q dividing 2^p + m (m = -k > 0), q-1 divides
p*(q-1), hence 2^(p*q) = 2^p = -m (mod q) automatically.  We then directly
test the strict predicate 2^(p*q) = -m (mod p*q) with n = p*q > max(m, 8e10).
This extends the prime-p search to composite/even p.
"""
import signal, sys, time
from pathlib import Path
from sympy import factorint

HERE = Path(__file__).resolve().parent.parent
DEFAULT_TARGET = HERE / "results" / "frontier_unsolved_k_8e10.txt"


class _Timeout(Exception):
    pass


def _alarm(signum, frame):
    raise _Timeout()


signal.signal(signal.SIGALRM, _alarm)


def main():
    lo_p = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    hi_p = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    timeout = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0
    target = Path(sys.argv[4]) if len(sys.argv) > 4 else DEFAULT_TARGET
    ms = [-int(x) for x in open(target) if x.strip() and not x.startswith("#")]
    found = {}
    skipped = 0
    t_all = time.time()
    for p in range(lo_p, hi_p + 1):
        if p == 1:
            continue
        t0 = time.time()
        hits = 0
        for m in ms:
            N = (1 << p) + m
            signal.alarm(int(timeout) if timeout >= 1 else 1)
            try:
                fac = factorint(N)
                signal.alarm(0)
            except (_Timeout, Exception):
                signal.alarm(0)
                skipped += 1
                continue
            for q in fac:
                if q < 2 or q == p:
                    continue
                n = p * q
                if n <= 8 * 10**10 or n <= m:
                    continue
                if pow(2, n, n) == n - m:
                    if m not in found or n < found[m]:
                        found[m] = n
                        hits += 1
                        print(f"FOUND m={m} p={p} q={q} n={n}", flush=True)
        print(f"p={p} done targets={len(ms)} new_hits={hits} "
              f"time={time.time()-t0:.1f}s", flush=True)
    print(f"DONE_ALLP range [{lo_p},{hi_p}] skipped_timeouts={skipped} "
          f"unique_found={len(found)} elapsed={time.time()-t_all:.1f}s", flush=True)
    print("FOUND_LIST", sorted(found.items()), flush=True)


if __name__ == "__main__":
    main()
