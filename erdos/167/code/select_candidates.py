#!/usr/bin/env python3
"""Select the only graphs that can attain tau = 2 nu from a sweep certificate file.

For a recorded pair (P, C) with p = |P| <= nu and tau <= c = |C|, if
tau = 2 nu then necessarily c >= 2 p; the sweep certifies c <= 2 p, so
tau = 2 nu forces c = 2 p.  Hence running the exact solver on every graph
whose recorded certificate has |C| = 2|P| decides the complete extremal set.

Usage: select_candidates.py certs.txt > candidates.g6
Prints the graph6 strings (first field of each certificate line).
"""

import re
import sys

CERT_RE = re.compile(r"^(\S+) P=(.*) C=(.*)$")


def field_size(field):
    return 0 if field == "" else len(field.split(";"))


def main():
    path = sys.argv[1]
    kept = total = 0
    for line in open(path):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        m = CERT_RE.match(line)
        assert m, line
        total += 1
        if field_size(m.group(3)) == 2 * field_size(m.group(2)):
            print(m.group(1))
            kept += 1
    print("kept %d of %d certificate graphs (|C| = 2|P|)" % (kept, total),
          file=sys.stderr)


if __name__ == "__main__":
    main()
