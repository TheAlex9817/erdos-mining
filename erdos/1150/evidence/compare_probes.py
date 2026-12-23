#!/usr/bin/env python3
"""Compare two Lean probe logs line by line after whitespace collapse.

Usage: compare_probes.py <solution.log> <comparator.log>
Exit 0 iff byte-identical after collapsing runs of whitespace (the same
normalisation the #604 verification used) and nonempty.
"""
import re
import sys


def norm(path):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    lines = [re.sub(r"\s+", " ", ln).strip() for ln in text.splitlines()]
    return [ln for ln in lines if ln]


def main():
    a, b = norm(sys.argv[1]), norm(sys.argv[2])
    print(f"lines: {len(a)} vs {len(b)}")
    if not a:
        print("EMPTY")
        return 2
    if a == b:
        print("IDENTICAL after whitespace collapse")
        return 0
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            print(f"first difference at line {i + 1}:")
            print(f"  solution : {x[:300]}")
            print(f"  comparator: {y[:300]}")
            return 1
    print("one log is a prefix of the other")
    return 1


if __name__ == "__main__":
    sys.exit(main())
