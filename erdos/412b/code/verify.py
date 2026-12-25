import subprocess, os, sys

def sigma_sieve(N):
    s = [0]*(N+1)
    for d in range(1, N+1):
        for m in range(d, N+1, d):
            s[m] += d
    return s

def a_upto(N):
    s = sigma_sieve(N)
    indeg = [0]*(N+1)
    for x in range(2, N+1):
        if s[x] <= N:
            indeg[s[x]] += 1
    c = 0
    res = {}
    for n in range(1, N+1):
        c += indeg[n]
        res[n] = n - c
    return res

# OEIS published checkpoints
published = {100:33, 1000:333, 10000:3282, 100000:32739, 1000000:327165, 10000000:3272134}
r = a_upto(200000)
for n,exp in published.items():
    if n <= 200000:
        assert r[n] == exp, (n, r[n], exp)
print("Python independent sieve OK for published checkpoints up to 1e7 (where applicable):")
for n in sorted(published):
    if n <= 200000:
        print(f"  a({n})={r[n]} (published {published[n]})")

binp = os.path.join(os.path.dirname(__file__), 'a216200')
if os.path.exists(binp):
    proc = subprocess.run([binp, '200000'], check=True, capture_output=True, text=True)
    txt = proc.stdout
    # compare all milestone lines
    for line in txt.splitlines():
        if line.startswith('n=') or line.startswith('N='):
            parts = line.replace('n=','').replace('N=','').split()
            nn = int(parts[0]); aa = int(parts[1].split('=')[1])
            assert r[nn] == aa, (nn, r[nn], aa)
    print("C binary cross-check OK for all milestones up to 200000:")
    print(txt.strip())
else:
    print("C binary not found; skipped")
print("a(200000)=", r[200000])