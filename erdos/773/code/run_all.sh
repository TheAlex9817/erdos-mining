#!/bin/sh
# Reproduce the package checks from final witnesses (no network needed).
set -eu
DIR=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
SCRATCH=${SCRATCH:-/tmp/opencode/773/repro}
mkdir -p "$SCRATCH"
nice -n 10 sh "$DIR/code/build.sh"
nice -n 10 python3 "$DIR/code/verify_independent.py"
# Rewrite each final witness to a text file and validate with the C checker.
nice -n 10 python3 - "$DIR" "$SCRATCH" <<'PY'
import json, pathlib, sys, subprocess
dirp, scratch = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
W = json.loads((dirp/'results'/'witnesses.json').read_text())
for n in range(69,91):
    p = scratch/f'witness_{n}.txt'
    p.write_text(' '.join(map(str, W[str(n)]['indices']))+'\n')
    r = subprocess.run([str(dirp/'code'/'sidon'),'validate',str(n),str(p)],capture_output=True,text=True,check=True)
    print(r.stdout.strip())
PY
# Small exact sanity checks
i=1
while [ $i -le 36 ]; do
  nice -n 10 "$DIR/code/sidon" exact $i "$SCRATCH/exact_$i.txt" >/dev/null
  i=$((i+1))
done
echo "exact small n=1..36 completed"
echo "run_all passed"
