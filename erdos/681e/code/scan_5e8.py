import time, json, math
from array import array

N = 500_000_000
KBUF = 300
M = N + KBUF

t0 = time.time()
spf = array('I', range(M+1))
for i in range(2, int(M**0.5)+1):
    if spf[i] == i:
        step = i
        start = i*i
        for j in range(start, M+1, step):
            if spf[j] == j:
                spf[j] = i
print("sieve done", round(time.time()-t0,1), flush=True)

exceptions = []
maxk = 0
maxk_n = None
maxk_m = None
dist = {}
checked = 0
ckpt = {}
last_exc = None

t1 = time.time()
for n in range(1, N+1):
    m = n+1
    if spf[m] < m:  # composite
        kmin = 1
    else:
        kmin = None
        k = 2
        while True:
            if k*k*k*k >= n + k:
                break
            mm = n + k
            p = spf[mm]
            if p < mm and p > k*k:
                kmin = k
                break
            k += 1
        if kmin is None:
            exceptions.append(n)
            last_exc = n
            continue
    if kmin > maxk:
        maxk = kmin
        maxk_n = n
        maxk_m = n + kmin
    dist[kmin] = dist.get(kmin, 0) + 1
    checked += 1
    if n % 5_000_000 == 0:
        ckpt[n] = {"maxk_so_far": maxk, "exceptions_so_far": len(exceptions), "last_exc_so_far": last_exc, "time": round(time.time()-t1,2)}
        print("n", n, "maxk", maxk, "exc", len(exceptions), "last", last_exc, "t", round(time.time()-t0,1), flush=True)

print("checked", checked, "exceptions", len(exceptions), flush=True)
print("maxk", maxk, "at n", maxk_n, "m", maxk_m, flush=True)
print("last exception", last_exc, flush=True)

out = {
    "N": N,
    "checked_n": checked,
    "num_exceptions": len(exceptions),
    "last_exception": last_exc,
    "max_exception": max(exceptions) if exceptions else None,
    "max_minimal_k": maxk,
    "max_minimal_k_n": maxk_n,
    "max_minimal_k_m": maxk_m,
    "distribution_minimal_k": dist,
    "checkpoints": ckpt,
    "runtime_sec": round(time.time()-t0,2),
}
# store exceptions list separately compressed? save full list
with open("results/exceptions_5e8.json","w") as f:
    json.dump(exceptions, f)
with open("results/scan_5e8_summary.json","w") as f:
    json.dump(out, f, indent=1)
print("saved", flush=True)
