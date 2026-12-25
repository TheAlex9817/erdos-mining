import gzip, csv, json, math, time, os

N = 5000
HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, "..", "results")

# Sieve smallest prime factor up to N
spf = list(range(N+1))
for i in range(2, int(N**0.5)+1):
    if spf[i] == i:
        for j in range(i*i, N+1, i):
            if spf[j] == j:
                spf[j] = i

# primes up to N
primes = [p for p in range(2, N+1) if spf[p] == p]
prime_to_idx = {p:i for i,p in enumerate(primes)}

def factor(n):
    # yield prime factors with multiplicity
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
sylvester_exceptions = []  # P <= k
# c candidates: pairs with P < n-k+1, k>=2
cands = []  # list of (c, n, k, P)
# track min c
min_c = None
min_c_pair = None
# store some extremals by c ascending
all_cand_small = []

table_path = os.path.join(OUT_DIR, "p_table.csv.gz")
with gzip.open(table_path, "wt", newline="") as gz:
    w = csv.writer(gz)
    w.writerow(["n", "k", "P"])
    for n in range(1, N+1):
        # exponent vector
        m = len(primes)  # but primes up to n sufficient; use global
        exp = [0]*len(primes)
        maxi = -1  # index into primes for current max with exp>0
        # C(n,0)=1
        for k in range(1, n//2 + 1):
            # transition: multiply by (n-k+1), divide by k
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
            # adjust maxi downward
            while maxi >= 0 and exp[maxi] <= 0:
                maxi -= 1
            if maxi < 0:
                P = 1
            else:
                P = primes[maxi]
            total_pairs += 1
            w.writerow([n, k, P])
            # checks
            if P <= k:
                if len(sylvester_exceptions) < 1000:
                    sylvester_exceptions.append((n, k, P))
            # c candidate if P < n-k+1 and k>=2
            if k >= 2 and P < (n - k + 1):
                try:
                    cval = math.log(P)/math.log(k) - 1.0
                except Exception:
                    cval = None
                if cval is not None:
                    if min_c is None or cval < min_c:
                        min_c = cval
                        min_c_pair = (n, k, P)
                    # keep small list
                    all_cand_small.append((cval, n, k, P))
        if n % 500 == 0:
            print(f"n={n} done, time={time.time()-t0:.1f}", flush=True)

# sort cands
all_cand_small.sort(key=lambda x: x[0])
top_c = all_cand_small[:50]

summary = {
    "N": N,
    "total_pairs": total_pairs,
    "sylvester_exceptions_count": len(sylvester_exceptions) if len(sylvester_exceptions)<1000 else ">=1000",
    "sylvester_exceptions_sample": sylvester_exceptions[:20],
    "min_c_estimate": min_c,
    "min_c_pair": min_c_pair,
    "top50_smallest_c": top_c,
}
with open(os.path.join(OUT_DIR, "census_summary.json"), "w") as f:
    json.dump(summary, f, indent=2)

print("DONE total_pairs", total_pairs, "min_c", min_c, "pair", min_c_pair)
print("sylvester exc count (capped)", len(sylvester_exceptions))
print("time", time.time()-t0)
