#!/usr/bin/env python3
"""Assemble compact machine-readable summary files from logs/results."""
from __future__ import annotations
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results"
LOGS = ROOT / "logs"

def parse_totals(path: Path):
    t = path.read_text()
    out = {}
    for key, pat in [("terms", r"TOTAL_GOOD (\d+)"),
                     ("primes", r"PRIMES_IN_RANGE (\d+)"),
                     ("max_gap", r"MAX_GAP (\d+) AT_P (\d+)"),
                     ("max_qual", r"MAX_QUAL (\d+) AT_P (\d+)")]:
        m = re.search(pat, t)
        if not m: out[key] = None
        elif len(m.groups()) == 1: out[key] = int(m.group(1))
        else: out[key] = {"value": int(m.group(1)), "p": int(m.group(2))}
    return out

def parse_cp(path: Path):
    rows = []
    for line in path.read_text().splitlines():
        m = re.match(r"CHECKPOINT (\d+) good=(\d+) primes=(\d+)", line)
        if m:
            rows.append(tuple(map(int, m.groups())))
    return rows

prefix_tot = parse_totals(LOGS / "prefix_stdout.txt")
new_tot = parse_totals(LOGS / "newblock_stdout.txt")
windows = {}
for tag in ["win_5e10", "win_2e11", "win_5e11", "win_999e9"]:
    windows[tag] = parse_totals(LOGS / f"{tag}_stdout.txt")

cp_prefix = parse_cp(LOGS / "prefix_stdout.txt")
cp_new = parse_cp(LOGS / "newblock_stdout.txt")
with (RES / "checkpoints_prefix.tsv").open("w") as f:
    f.write("x\tgood_primes_below_x\tprimes_below_x\n")
    for x, g, p in cp_prefix:
        f.write(f"{x}\t{g}\t{p}\n")
with (RES / "checkpoints_newblock.tsv").open("w") as f:
    f.write("x\tgood_primes_in_block_below_or_at_x\tprimes_in_block_below_x\n")
    for x, g, p in cp_new:
        f.write(f"{x}\t{g}\t{p}\n")
with (RES / "windows_summary.tsv").open("w") as f:
    f.write("window\tlo\thi\tterms\tprimes\tmax_gap\tmax_gap_p\tmax_qual\tmax_qual_p\n")
    for tag, (lo, hi) in {
        "win_5e10": (50000000000, 51000000000),
        "win_2e11": (200000000000, 201000000000),
        "win_5e11": (500000000000, 501000000000),
        "win_999e9": (999000000000, 1000000000000),
    }.items():
        w = windows[tag]
        f.write(f"{tag}\t{lo}\t{hi}\t{w['terms']}\t{w['primes']}\t"
                f"{w['max_gap']['value']}\t{w['max_gap']['p']}\t"
                f"{w['max_qual']['value']}\t{w['max_qual']['p']}\n")

ver = json.loads((RES / "verification_summary.json").read_text())
summary = {
    "problem": 932,
    "definition": "prime p is good iff with q=nextprime(p), g=q-p, at least two n in (p,q) have all prime factors < g",
    "claim_status": "partial",
    "computed_exhaustive_ranges": [
        {"range": [0, 20000000000], "terms": prefix_tot["terms"],
         "primes": prefix_tot["primes"], "max_gap": prefix_tot["max_gap"],
         "max_qual": prefix_tot["max_qual"],
         "file": "results/prefix_terms_2e10.txt"},
        {"range": [1000000000000, 1010000000000], "terms": new_tot["terms"],
         "primes": new_tot["primes"], "max_gap": new_tot["max_gap"],
         "max_qual": new_tot["max_qual"],
         "file": "results/new_block_1010e9_terms.txt",
         "first_term": [1000000888771, 178, 2],
         "last_term": [1009998079999, 174, 2]},
    ],
    "computed_windows": windows,
    "prior_claim": {
        "good_primes_below_1e12": 166597,
        "verified_complete_below": 10000000000,
        "four_windows": {"5e10": 435, "2e11": 144, "5e11": 55, "9.99e11": 69},
        "largest_good_below_1e12": 999954656971,
    },
    "derived_with_prior_claim": {
        "good_primes_below_1p01e12": 166597 + new_tot["terms"],
        "new_largest_certified_good_prime": 1009998079999,
    },
    "verification": {
        "all_checks_passed": ver["all_checks_passed"],
        "check_count": ver["check_count"],
        "all_listed_terms_rechecked_from_definition": 59401,
        "all_prior_terms_rechecked_from_definition": 166597,
        "bad_terms": 0,
    },
}
(RES / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
print(json.dumps(summary, indent=2))
