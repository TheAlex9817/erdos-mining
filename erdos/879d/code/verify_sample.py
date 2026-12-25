import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FAST_SRC = HERE / "a186736_fast.cpp"
TABLE = ROOT / "results" / "G_100001_200000.txt"

def main():
    with tempfile.TemporaryDirectory(prefix="a186736_verify_") as td:
        fast_bin = Path(td) / "a186736_fast"
        subprocess.check_call(["g++", "-O2", "-std=c++17", str(FAST_SRC), "-o", str(fast_bin)])
        table = {}
        with TABLE.open() as f:
            for line in f:
                n, v = line.split()
                table[int(n)] = int(v)
        vals = sorted(set([100001 + i * 1000 for i in range(100)] + [199999, 200000]))
        errs = 0
        for n in vals:
            out = subprocess.check_output([str(fast_bin), str(n)]).decode().strip()
            fv = int(out)
            tv = table[n]
            if fv != tv:
                errs += 1
                print(f"MISMATCH n={n}: fast={fv} table={tv}")
        print(f"sample_count={len(vals)} mismatches={errs} min={min(vals)} max={max(vals)}")
        if errs:
            sys.exit(1)

if __name__ == "__main__":
    main()
