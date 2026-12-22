#!/usr/bin/env python3
"""Generate benchmark CNFs used by test_tools.sh.

Usage:
  gen_cnf.py php P H    > php_P_H.cnf     pigeonhole PHP(P,H): UNSAT iff P > H
  gen_cnf.py k4col K C  > k4_K_C.cnf      coloring K_K with C colors: UNSAT iff C < K
"""

import sys


def emit(nv, clauses):
    print(f"p cnf {nv} {len(clauses)}")
    for cl in clauses:
        print(" ".join(map(str, cl)), "0")


def php(pigeons, holes):
    def v(p, h):
        return (p - 1) * holes + h

    clauses = []
    for p in range(1, pigeons + 1):
        clauses.append([v(p, h) for h in range(1, holes + 1)])
    for h in range(1, holes + 1):
        for p in range(1, pigeons + 1):
            for q in range(p + 1, pigeons + 1):
                clauses.append([-v(p, h), -v(q, h)])
    print(f"c pigeonhole PHP({pigeons},{holes})")
    emit(pigeons * holes, clauses)


def k4col(n, colors):
    def v(x, c):
        return (x - 1) * colors + c

    clauses = []
    for x in range(1, n + 1):
        clauses.append([v(x, c) for c in range(1, colors + 1)])
        for c1 in range(1, colors + 1):
            for c2 in range(c1 + 1, colors + 1):
                clauses.append([-v(x, c1), -v(x, c2)])
    for x in range(1, n + 1):
        for y in range(x + 1, n + 1):
            for c in range(1, colors + 1):
                clauses.append([-v(x, c), -v(y, c)])
    print(f"c coloring K{n} with {colors} colors")
    emit(n * colors, clauses)


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "php":
        php(int(sys.argv[2]), int(sys.argv[3]))
    elif len(sys.argv) == 4 and sys.argv[1] == "k4col":
        k4col(int(sys.argv[2]), int(sys.argv[3]))
    else:
        sys.exit(__doc__)
