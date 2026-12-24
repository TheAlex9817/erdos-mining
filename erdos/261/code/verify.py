#!/usr/bin/env python3
"""Independent exact verifier for Erdos #261 witnesses."""
import gzip, sys, os

def verify_line(n, a):
    if len(a) < 2:
        return False, "t<2"
    if len(set(a)) != len(a):
        return False, "not distinct"
    if any(x < 1 for x in a):
        return False, "a_i<1"
    M = max(a + [n])
    lhs = n * (1 << (M - n))
    rhs = sum(x * (1 << (M - x)) for x in a)
    if lhs != rhs:
        return False, "identity mismatch"
    return True, "ok"

def read_lines(path):
    if path.endswith(".gz"):
        with gzip.open(path, "rt") as f:
            for line in f:
                yield line
    else:
        with open(path) as f:
            for line in f:
                yield line

def main():
    if len(sys.argv) < 2:
        print("usage: verify.py <witness_file.tsv[.gz]> [expected_nmin] [expected_nmax]")
        sys.exit(2)
    path = sys.argv[1]
    nmin = int(sys.argv[2]) if len(sys.argv) > 2 else None
    nmax = int(sys.argv[3]) if len(sys.argv) > 3 else None
    seen = []
    allok = True
    for line in read_lines(path):
        line = line.strip()
        if not line:
            continue
        n_str, a_str = line.split("\t")
        n = int(n_str)
        a = [int(x) for x in a_str.split(",")]
        ok, msg = verify_line(n, a)
        if not ok:
            allok = False
            print(f"FAIL n={n}: {msg}")
        seen.append(n)
    # coverage check
    if nmin is not None and nmax is not None:
        expected = list(range(nmin, nmax + 1))
        if seen != expected:
            allok = False
            missing = sorted(set(expected) - set(seen))
            extra = sorted(set(seen) - set(expected))
            print(f"COVERAGE FAIL: missing={missing[:10]} extra={extra[:10]}")
        else:
            print(f"Coverage OK: {nmin}..{nmax} ({len(seen)} values)")
    print("ALL OK" if allok else "FAILURES PRESENT")
    sys.exit(0 if allok else 1)

if __name__ == "__main__":
    main()
PY