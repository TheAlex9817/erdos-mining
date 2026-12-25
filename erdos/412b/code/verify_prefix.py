import os

existing = {
    1000000: 327165,
    10000000: 3272134,
    50000000: 16362003,
    100000000: 32725117,
}
new_path = os.path.join(os.path.dirname(__file__), '..', 'results', 'a_2e8.txt')
vals = {}
for line in open(new_path):
    line=line.strip()
    if not line: continue
    key = 'n=' if line.startswith('n=') else ('N=' if line.startswith('N=') else None)
    if key:
        parts = line.replace('n=','').replace('N=','').split()
        n = int(parts[0]); a = int(parts[1].split('=')[1])
        vals[n] = a

mism = 0
for n,exp in existing.items():
    got = vals.get(n)
    status = "OK" if got == exp else "MISMATCH"
    if got != exp: mism += 1
    print(f"a({n}): new={got} existing={exp} {status}")
print(f"prefix mismatches: {mism}")
assert mism == 0
print("PREFIX VERIFICATION PASSED (0 mismatches)")