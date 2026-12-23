#!/usr/bin/env python3
"""Compare pp.all probe outputs for the six definitions and the theorem type.

The probe logs are merged files, so a block ends at the next top-level entry:
a line starting at column 0 with a declaration keyword, an `OAI.` check line,
or an `'OAI.` axiom line. Each block is compared independently after
whitespace normalisation.
"""
import re
import sys

NAMES = [
    "OAI.LargePrimeGaps.prime",
    "OAI.LargePrimeGaps.largeGapIndices",
    "OAI.Problem344.primeAt",
    "OAI.Problem344.initialCount",
    "OAI.Problem344.lowerAsymptoticDensity",
    "OAI.Problem344.ratioIncreaseIndices",
    "OAI.Problem344.large_gaps_and_ratio_density",
]

END = re.compile(r"\n(?=(?:def |theorem |lemma |abbrev |opaque |OAI\.|'OAI\.))")


def blocks(path):
    text = open(path, encoding="utf-8").read()
    # Drop the compile-status trailer appended by the build wrapper.
    text = re.sub(r"\n\[\d{4}-\d{2}-\d{2}T[^\]]*\] [^\n]*rc=\d+\s*$", "", text)
    out = {}
    for name in NAMES:
        pat = re.compile(rf"^(\S+ )?{re.escape(name)}(\.\S+)?(\s|:|$)", re.M)
        m = pat.search(text)
        if not m:
            out[name] = None
            continue
        rest = text[m.end():]
        e = END.search(rest)
        end = m.end() + e.start() if e else len(text)
        block = re.sub(r"\s*\[\d{4}-\d{2}-\d{2}T.*$", "", text[m.start():end])
        out[name] = " ".join(block.split())
    return out


def main(sol, cmp_):
    a = blocks(sol)
    b = blocks(cmp_)
    ok = True
    for name in NAMES:
        if a[name] is None or b[name] is None:
            print(f"MISSING {name}: sol={a[name] is not None} cmp={b[name] is not None}")
            ok = False
        elif a[name] == b[name]:
            print(f"MATCH   {name} ({len(a[name])} chars)")
        else:
            ok = False
            print(f"MISMATCH {name}")
            for i, (x, y) in enumerate(zip(a[name], b[name])):
                if x != y:
                    print(f"  first diff at {i}:")
                    print(f"    sol={a[name][max(0,i-70):i+70]!r}")
                    print(f"    cmp={b[name][max(0,i-70):i+70]!r}")
                    break
            else:
                print(f"  length differs: {len(a[name])} vs {len(b[name])}")
    print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
