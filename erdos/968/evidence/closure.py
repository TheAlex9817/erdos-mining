#!/usr/bin/env python3
"""Compute the OAI-module import closure of a target module from the exported
openai/math tree at adc7f124, and emit the serial build order."""
import os
import re
import sys

ROOT = "/home/alexis/erdos968-verify/openai-math-adc/lean"
TARGET = sys.argv[1] if len(sys.argv) > 1 else "OAI.NumberTheory.PrimeGaps.RatioCorollary"


def path_for(mod):
    return os.path.join(ROOT, mod.replace(".", "/") + ".lean")


def imports_of(path):
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            m = re.match(r"\s*import\s+(\S+)", line)
            if m:
                out.append(m.group(1))
    return out


# Transitive closure.
deps = {}
local = []
external = set()
stack = [TARGET]
while stack:
    mod = stack.pop()
    if mod in deps:
        continue
    p = path_for(mod)
    if not os.path.exists(p):
        deps[mod] = []
        external.add(mod)
        continue
    local.append(mod)
    ds = imports_of(p)
    deps[mod] = ds
    stack.extend(ds)

# Topological order (postorder DFS) restricted to local modules.
order = []
state = {}


def visit(m):
    st = state.get(m)
    if st == 2:
        return
    if st == 1:
        raise SystemExit(f"import cycle at {m}")
    state[m] = 1
    for d in deps.get(m, []):
        if d in deps and os.path.exists(path_for(d)):
            visit(d)
    state[m] = 2
    order.append(m)


visit(TARGET)

local_set = set(local)
ext_nonmath = sorted(e for e in external if not e.startswith("Mathlib"))
mathlib_imports = sorted(e for e in external if e.startswith("Mathlib"))

out = "/home/alexis/erdos968-verify/module-order.txt"
with open(out, "w", encoding="utf-8") as f:
    f.write("\n".join(order) + "\n")

print(f"target: {TARGET}")
print(f"local OAI modules in closure: {len(order)}")
print(f"mathlib modules directly imported: {len(mathlib_imports)}")
print(f"non-mathlib external imports: {ext_nonmath}")
tot_lines = 0
for m in order:
    with open(path_for(m), encoding="utf-8") as f:
        tot_lines += sum(1 for _ in f)
print(f"total lines in local closure: {tot_lines}")
print(f"build order written to {out}")
