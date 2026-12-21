#!/usr/bin/env python3
"""Assemble the n = 9 certificate from the run logs and patch the README.

Checks that every one of the 16 profiles was fully decided (all runs pruned,
no survivor, no cap), writes the results table into README.md and appends the
decision log to final_run.log.
"""
import re

LINES = [l.strip() for l in open("decide_all.log") if l.startswith("(")]
prof = {}
for l in LINES:
    m = re.match(r"\(([^)]*)\): cases=(\d+) runs=(\d+) pruned=(\d+) survivor=(\d+) "
                 r"cap=(\d+) nodes=(\d+) ([\d.]+)s", l)
    assert m, l
    key = tuple(int(t) for t in m.group(1).split(","))
    prof[key] = dict(cases=int(m.group(2)), runs=int(m.group(3)),
                     pruned=int(m.group(4)), survivor=int(m.group(5)),
                     cap=int(m.group(6)), nodes=int(m.group(7)),
                     seconds=float(m.group(8)))
assert len(prof) == 16, len(prof)
assert all(p["pruned"] == p["runs"] and p["survivor"] == 0 and p["cap"] == 0
           for p in prof.values()), "not everything decided"
tot_runs = sum(p["runs"] for p in prof.values())
tot_nodes = sum(p["nodes"] for p in prof.values())
tot_sec = sum(p["seconds"] for p in prof.values())
print(f"16/16 profiles decided; runs={tot_runs} nodes={tot_nodes} "
      f"cpu-time-in-profile-seconds={tot_sec:.0f}")

table = "```\n" + "\n".join(LINES) + "\n```\n\n"
table += (f"Totals: {len(prof)} profiles, {tot_runs} runs, {tot_nodes} boxes "
          f"visited, every run pruned (no survivor, no cap).")
src = open("README.md").read()
assert "RESULTS_TABLE_HERE" in src
open("README.md", "w").write(src.replace("RESULTS_TABLE_HERE", table))

with open("final_run.log", "a") as f:
    f.write("\n".join(LINES) + "\n")
print("README.md patched, final_run.log completed")
