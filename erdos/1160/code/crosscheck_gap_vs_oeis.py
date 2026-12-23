#!/usr/bin/env python3
"""Cross-check our own SmallGroups counts against the OEIS A000001 snapshot.

Inputs
  data/g_smallgroups_gap.csv      n,count   (NA = not in the library) -- our GAP run
  data/oeis_A000001_b000001.txt    n count   (OEIS b-file, 0 <= n <= 2047)
  data/oeis_A000679_b000679.txt    m count   (number of groups of order 2^m, m <= 10)

The script fails (exit 1) on any disagreement.  It is deliberately a separate
program from verify_1160.py so that the data path is checked twice.
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


def load_pairs(path):
    """Read 'n<sep>value' lines (sep is ',' or whitespace); NA -> None."""
    table = {}
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split(",") if "," in line else line.split()
        if len(parts) != 2:
            sys.exit(f"malformed line in {path}: {line!r}")
        n, v = parts
        n = int(n)
        if n in table:
            sys.exit(f"duplicate n={n} in {path}")
        table[n] = None if v == "NA" else int(v)
    return table


def main():
    gap = load_pairs(DATA / "g_smallgroups_gap.csv")
    oeis = load_pairs(DATA / "oeis_A000001_b000001.txt")
    a679 = load_pairs(DATA / "oeis_A000679_b000679.txt")
    failures = []

    # 1. The OEIS snapshot must be complete for 0..2047 and positive for n >= 1.
    expected = set(range(0, 2048))
    if set(oeis) != expected:
        failures.append(f"OEIS b-file is not exactly n=0..2047 (missing {sorted(expected-set(oeis))[:5]}, extra {sorted(set(oeis)-expected)[:5]})")
    if any(v <= 0 for n, v in oeis.items() if n >= 1):
        failures.append("OEIS b-file has a non-positive value for some n >= 1")

    # 2. The GAP run must be complete for 1..2000 and NA only at 1024.
    expected = set(range(1, 2001))
    if set(gap) != expected:
        failures.append("GAP output is not exactly n=1..2000")
    nas = sorted(n for n, v in gap.items() if v is None)
    if nas != [1024]:
        failures.append(f"GAP NA entries are {nas}, expected exactly [1024]")

    # 3. Every order where both sources have a value must agree.
    compared = 0
    for n in sorted(set(gap) & set(oeis)):
        if gap[n] is None or oeis[n] is None:
            continue
        compared += 1
        if gap[n] != oeis[n]:
            failures.append(f"mismatch at n={n}: GAP={gap[n]} OEIS={oeis[n]}")
    if compared != 1999:
        failures.append(f"compared {compared} values, expected 1999")

    # 4. Order 1024: absent from the library; the OEIS snapshot gives the cited value.
    if gap.get(1024) is not None:
        failures.append("GAP unexpectedly has a value for order 1024")
    if oeis.get(1024) != 49487367289:
        failures.append(f"OEIS value at 1024 is {oeis.get(1024)}, expected 49487367289")

    # 5. Powers of two: g(2^m) must match A000679 for m <= 9 (computed by us).
    for m in range(0, 10):
        n = 2 ** m
        if gap[n] != a679[m] or oeis[n] != a679[m]:
            failures.append(f"g(2^{m}) = {a679[m]} but GAP={gap[n]} OEIS={oeis[n]}")
    if a679.get(10) != oeis[1024]:
        failures.append(f"A000679(10)={a679.get(10)} != OEIS A000001(1024)={oeis[1024]}")

    print("cross-check GAP SmallGroups vs OEIS A000001 snapshot")
    print(f"  orders compared with both sources : {compared}")
    print(f"  OEIS snapshot range               : 0..{max(oeis)}")
    print(f"  GAP NA entries                    : {nas}")
    print(f"  g(1024) (cited, not in library)    : {oeis[1024]}")
    print(f"  A000679 m=0..10                   : {[a679[m] for m in range(11)]}")
    if failures:
        print("FAIL:")
        for f in failures:
            print("  -", f)
        return 1
    print("RESULT: PASS (all shared values agree)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
