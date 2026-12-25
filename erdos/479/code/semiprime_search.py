#!/usr/bin/env python3
"""Seek strict negative-k witnesses n = p*q for Erdős #479 (2^n = k mod n).

Construction used: let k = -m and let p, q be odd primes with n = p*q.
Modulo q, 2^(p*q) = 2^p (mod q) because q-1 divides p*(q-1), so
  q | (2^p + m)
is necessary and sufficient for the q-part; the p-part is then checked
directly.  Equivalently, for each odd prime p and each target m we factor
N = 2^p + m, and for every prime factor q != p we test
  pow(2, q, p) == (-m) % p
and finally the exact strict predicate pow(2, p*q, p*q) == p*q - m with
p*q > max(|m|, 8*10^10).

This is a constructive number-theoretic search, NOT an exhaustive scan of n.
Every printed FOUND row is additionally checked by the exact predicate here
and independently by verify.py and VerifyWitnesses.java.

Usage:
  python semiprime_search.py LO_P HI_P [TIMEOUT_SECONDS] [TARGET_FILE]
Prints progress and FOUND lines; exits 0.
"""
import signal, sys, time
from pathlib import Path
from sympy import factorint, primerange

HERE = Path(__file__).resolve().parent.parent
DEFAULT_TARGET = HERE / "results" / "frontier_unsolved_k_8e10.txt"


class _Timeout(Exception):
    pass


def _alarm(signum, frame):
    raise _Timeout()


signal.signal(signal.SIGALRM, _alarm)


def main():
    if len(sys.argv) < 3:
        print("usage: semiprime_search.py LO_P HI_P [TIMEOUT_SECONDS] [TARGET_FILE]",
              file=sys.stderr)
        sys.exit(2)
    plo, phi = int(sys.argv[1]), int(sys.argv[2])
    timeout = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0
    target = Path(sys.argv[4]) if len(sys.argv) > 4 else DEFAULT_TARGET
    ms = [-int(line) for line in open(target)
          if line.strip() and not line.startswith("#")]
    found = {}
    skipped = 0
    t_all = time.time()
    for p in primerange(plo, phi + 1):
        t0 = time.time()
        hits = 0
        nf = 0
        sk = 0
        for m in ms:
            N = (1 << p) + m
            signal.alarm(int(timeout) if timeout >= 1 else 1)
            try:
                fac = factorint(N)
                signal.alarm(0)
            except (_Timeout, Exception):
                signal.alarm(0)
                sk += 1
                skipped += 1
                continue
            nf += 1
            for q in fac:
                if q == p or q < 2:
                    continue
                if pow(2, q, p) != (-m) % p:
                    continue
                n = p * q
                if n > m and pow(2, n, n) == n - m and n > 8 * 10**10:
                    if m not in found or n < found[m]:
                        found[m] = n
                        hits += 1
                        print(f"FOUND m={m} p={p} q={q} n={n}", flush=True)
        print(f"p={p} done targets={len(ms)} factored={nf} skip={sk} "
              f"new_hits={hits} time={time.time()-t0:.1f}s", flush=True)
    print(f"DONE range [{plo},{phi}] skipped_timeouts={skipped} "
          f"unique_found={len(found)} elapsed={time.time()-t_all:.1f}s", flush=True)
    print("FOUND_LIST", sorted(found.items()), flush=True)


if __name__ == "__main__":
    main()
