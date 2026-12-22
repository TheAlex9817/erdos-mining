#!/usr/bin/env python3
"""Print the key table of the saved #699 sweeps (out/*.json)."""
import json

FILES = [
    ("main ge J=100", "out/sweep_J100_ge.json"),
    ("main ge J=200", "out/sweep_J200_ge.json"),
    ("main ge J=500", "out/sweep_J500_ge.json"),
    ("main ge J=1000", "out/sweep_J1000_ge.json"),
    ("robust ge J=100 n<=2j^2", "out/sweep_J100_mult2_ge.json"),
    ("robust ge J=100 n<=3j^2", "out/sweep_J100_mult3_ge.json"),
]


def main():
    print("Erdos #699 exact sweeps (ge variant: prime p >= i)")
    print("domain: 2 <= i < j <= n/2, j <= J, n <= mult*j^2   [i = 1: Lemma Z]")
    print()
    print("run                       J  mult         triples     checked"
          "      pruned_P       pruned_S    pruned_I  cex  time_s")
    for label, path in FILES:
        d = json.load(open(path))
        print("%-25s %4d %5d  %15d  %10d  %13d  %14d  %10d  %3d  %7.2f" % (
            label, d["J"], d["mult"], d["triples_total"], d["checked"],
            d["pruned_P"], d["pruned_S"], d["pruned_I"],
            d["counterexample_count"], d["elapsed_s"]))
        print("    rows_digest_sha256 =", d["rows_digest_sha256"])
    print()
    print("cross-checks: filtered sweep vs brute force (no S/I filters;")
    print("only n prime is skipped, where p = n trivially divides both)")
    for J in (50, 100):
        for v in ("ge", "gt"):
            a = json.load(open(f"out/cross_J{J}_{v}.json"))
            b = json.load(open(f"out/cross_J{J}_{v}_brute.json"))
            ca = sorted((c["n"], c["i"], c["j"]) for c in a["counterexamples"])
            cb = sorted((c["n"], c["i"], c["j"]) for c in b["counterexamples"])
            print(f"  J={J:3d} {v}: filtered={len(ca):2d} brute={len(cb):2d} "
                  f"equal={ca == cb}  cex={ca}")
            if v == "gt" and ca:
                print("      gcds:", [(c["n"], c["i"], c["j"], c["g"])
                                      for c in a["counterexamples"]])


if __name__ == "__main__":
    main()
