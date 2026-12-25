import gzip, csv, json, math, time, os

N = 10000
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT_DIR = os.path.join(ROOT, "results")
LOG_DIR = os.path.join(ROOT, "logs")

# Sieve smallest prime factor up to N
spf = list(range(N+1))
for i in range(2, int(N**0.5)+1):
    if spf[i] == i:
        for j in range(i*i, N+1, i):
            if spf[j] == j:
                spf[j] = i

primes = [p for p in range(2, N+1) if spf[p] == p]
prime_to_idx = {p:i for i,p in enumerate(primes)}

def factor(n):
    res = []
    while n > 1:
        p = spf[n]
        cnt = 0
        while n % p == 0:
            n //= p
            cnt += 1
        res.append((p, cnt))
    return res

t0 = time.time()
total_pairs = 0
sylvester_exceptions = []
min_c = None
min_c_pair = None
all_cand_small = []
checkpoint_times = []

table_path = os.path.join(OUT_DIR, "p_table.csv.gz")
with gzip.open(table_path, "wt", newline="") as gz:
    w = csv.writer(gz)
    w.writerow(["n", "k", "P"])
    for n in range(1, N+1):
        exp = [0]*len(primes)
        maxi = -1
        for k in range(1, n//2 + 1):
            a = n - k + 1
            for p, cnt in factor(a):
                idx = prime_to_idx[p]
                exp[idx] += cnt
                if maxi < 0 or p > primes[maxi]:
                    maxi = idx
            b = k
            for p, cnt in factor(b):
                idx = prime_to_idx[p]
                exp[idx] -= cnt
            while maxi >= 0 and exp[maxi] <= 0:
                maxi -= 1
            if maxi < 0:
                P = 1
            else:
                P = primes[maxi]
            total_pairs += 1
            w.writerow([n, k, P])
            if P <= k:
                if len(sylvester_exceptions) < 100000:
                    sylvester_exceptions.append((n, k, P))
            if k >= 2 and P < (n - k + 1):
                try:
                    cval = math.log(P)/math.log(k) - 1.0
                except Exception:
                    cval = None
                if cval is not None:
                    if min_c is None or cval < min_c:
                        min_c = cval
                        min_c_pair = (n, k, P)
                    all_cand_small.append((cval, n, k, P))
        if n % 500 == 0:
            elapsed = time.time()-t0
            checkpoint_times.append((n, elapsed, total_pairs))
            print(f"n={n} done, pairs={total_pairs}, time={elapsed:.1f}", flush=True)

all_cand_small.sort(key=lambda x: x[0])
top_c = all_cand_small[:50]

summary = {
    "N": N,
    "total_pairs": total_pairs,
    "sylvester_exceptions_count": len(sylvester_exceptions),
    "sylvester_exceptions_sample": sylvester_exceptions[:50],
    "sylvester_exceptions_all": sylvester_exceptions if len(sylvester_exceptions) <= 1000 else "capped",
    "min_c_estimate": min_c,
    "min_c_pair": list(min_c_pair) if min_c_pair else None,
    "top50_smallest_c": top_c,
    "checkpoint_times": checkpoint_times,
}
with open(os.path.join(OUT_DIR, "census_summary.json"), "w") as f:
    json.dump(summary, f, indent=2)

if sylvester_exceptions:
    with open(os.path.join(OUT_DIR, "sylvester_exceptions.json"), "w") as f:
        json.dump(sylvester_exceptions, f)

print("DONE total_pairs", total_pairs, "min_c", min_c, "pair", min_c_pair)
print("sylvester exc count", len(sylvester_exceptions))
print("time", time.time()-t0)
