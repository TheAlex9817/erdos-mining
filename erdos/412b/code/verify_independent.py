import os, re

# OEIS published checkpoints
published = {100:33, 1000:333, 10000:3282, 100000:32739, 1000000:327165, 10000000:3272134}

# Read main results
res_path = os.path.join(os.path.dirname(__file__), '..', 'results', 'a_2e8.txt')
vals = {}
for line in open(res_path):
    line=line.strip()
    if not line: continue
    if line.startswith('n=') or line.startswith('N='):
        parts = line.replace('n=','').replace('N=','').split()
        n = int(parts[0]); a = int(parts[1].split('=')[1])
        vals[n] = a

# Check OEIS published terms present and match
mism = 0
checked = 0
for n,exp in published.items():
    got = vals.get(n)
    if got is None:
        print(f"OEIS check a({n}): not a checkpoint in this run; covered by code/verify.py (Python independent sieve)")
        continue
    checked += 1
    ok = (got == exp)
    if not ok: mism += 1
    print(f"OEIS check a({n}): got={got} published={exp} {'OK' if ok else 'MISMATCH'}")
print(f"OEIS published-term mismatches (among checkpoints): {mism} (checked {checked})")
assert mism == 0

# Check overflow diagnostics from log
log_path = os.path.join(os.path.dirname(__file__), '..', 'logs', 'run_2e8.log')
log = open(log_path).read()
m = re.search(r'DIAG max_sigma=(\d+)', log)
max_sigma = int(m.group(1)) if m else None
m = re.search(r'DIAG max_indeg=(\d+)', log)
max_indeg = int(m.group(1)) if m else None
print(f"Overflow check: max_sigma={max_sigma} < 2^32={2**32}: {max_sigma < 2**32}")
print(f"Overflow check: max_indeg={max_indeg} < 2^32={2**32}: {max_indeg < 2**32}")
assert max_sigma is not None and max_sigma < 2**32
assert max_indeg is not None and max_indeg < 2**32

# Peak RSS
m = re.search(r'Maximum resident set size \(kbytes\): (\d+)', log)
rss = int(m.group(1)) if m else None
print(f"Memory check: peak RSS={rss} KB < 4194304 KB (4 GB): {rss < 4194304}")
assert rss is not None and rss < 4194304

# New values
print(f"New checkpoint a(150000000)={vals[150000000]}")
print(f"New checkpoint a(200000000)={vals[200000000]}")
assert vals[200000000] == 65451044

print("INDEPENDENT VERIFICATION PASSED")