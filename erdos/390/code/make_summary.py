#!/usr/bin/env python3
"""Build results/summary.tsv from the verified certificate JSON files."""
import glob, json, math, os
from fractions import Fraction

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
paths = sorted(glob.glob(os.path.join(HERE, "results", "certs", "cert390-*.json")),
               key=lambda p: int(os.path.basename(p).split("-")[-1].split(".")[0]))
rows = []
for p in paths:
    c = json.load(open(p))
    n, f = c["n"], c["f"]
    delta = f - 2 * n
    ratio = delta * math.log(n) / n
    D = Fraction(c["D"][0], c["D"][1])
    rows.append((n, f, delta, ratio, len(c["witness"]), str(D)))
with open(os.path.join(HERE, "results", "summary.tsv"), "w") as fh:
    fh.write("n\tf_n\tf_minus_2n\t(f-2n)_ln_n_over_n\twitness_size\tD_y\n")
    for r in rows:
        fh.write(f"{r[0]}\t{r[1]}\t{r[2]}\t{r[3]:.6f}\t{r[4]}\t{r[5]}\n")
print(f"wrote {len(rows)} rows")
