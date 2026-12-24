import time, json, math, os

N = 10_000_000
KBUF = 200
M = N + KBUF

t0 = time.time()
# spf sieve
spf = list(range(M+1))
for i in range(2, int(M**0.5)+1):
    if spf[i] == i:
        for j in range(i*i, M+1, i):
            if spf[j] == j:
                spf[j] = i
print("sieve done", time.time()-t0, flush=True)

exceptions = []
maxk = 0
maxk_n = None
maxk_m = None
# distribution of minimal k
dist = {}
checked = 0
# checkpoint every 1e6
ckpt = {}

t1 = time.time()
for n in range(1, N+1):
    m = n+1
    # k=1
    if spf[m] != m and spf[m] < m:  # composite
        # lpf>1 always
        kmin = 1
    else:
        kmin = None
        k = 2
        while True:
            # stop when k^4 >= n+k
            if k*k*k*k >= n + k:
                break
            mm = n + k
            p = spf[mm]
            if p != mm and p > k*k:  # composite and lpf>k^2
                kmin = k
                break
            k += 1
        if kmin is None:
            exceptions.append(n)
            continue
    if kmin > maxk:
        maxk = kmin
        maxk_n = n
        maxk_m = n + kmin
    dist[kmin] = dist.get(kmin, 0) + 1
    checked += 1
    if n % 1_000_000 == 0:
        ckpt[n] = {"maxk_so_far": maxk, "exceptions_so_far": len(exceptions), "time": round(time.time()-t1,2)}
        print("n", n, "maxk", maxk, "exc", len(exceptions), "t", round(time.time()-t0,1), flush=True)

print("checked", checked, "exceptions", len(exceptions), flush=True)
print("maxk", maxk, "at n", maxk_n, "m", maxk_m, flush=True)
print("exceptions", exceptions[:50], "..." if len(exceptions)>50 else "", flush=True)
print("dist", dist, flush=True)

out = {
    "N": N,
    "checked_n": checked,
    "exceptions": exceptions,
    "max_minimal_k": maxk,
    "max_minimal_k_n": maxk_n,
    "max_minimal_k_m": maxk_m,
    "distribution_minimal_k": dist,
    "checkpoints": ckpt,
    "runtime_sec": round(time.time()-t0,2),
}
with open("/home/alexis/Documentos/git/General/erdos/681/results/scan_1e7.json","w") as f:
    json.dump(out, f, indent=1)
print("saved", flush=True)
