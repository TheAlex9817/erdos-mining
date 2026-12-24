import subprocess, os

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

r = a_upto(2000)
assert r[100] == 33, r[100]
assert r[1000] == 333, r[1000]
print("Python independent check OK: a(100)=33, a(1000)=333, a(2000)=", r[2000])

binp = os.path.join(os.path.dirname(__file__), '..', 'code', 'a216200')
if os.path.exists(binp):
    subprocess.run([binp, '1000', '/tmp/scratchpad_verify_1000.txt'], check=True, capture_output=True)
    txt = open('/tmp/scratchpad_verify_1000.txt').read()
    assert 'a=333' in txt, txt
    print("C binary check OK:", txt.strip().splitlines()[-1])
else:
    print("C binary not found; skipped")
