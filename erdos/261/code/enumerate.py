#!/usr/bin/env python3
import argparse, time, json, os

def enumerate_subsets(L, n_min, n_max):
    # D subset of {1..L}; compute n = sum d 2^(L-d) / (2^L - sum 2^(L-d))
    # only t>=2
    full = 1 << L
    # precompute pow2[d-1]? We'll compute per mask maybe.
    # To speed, iterate masks 0..2^L-1
    results = {}  # n -> tuple of d sorted
    count_masks = 0
    t0=time.time()
    for mask in range(1, full):
        # popcount
        pc = mask.bit_count()
        if pc < 2:
            continue
        num = 0
        den = full
        m = mask
        # iterate set bits
        # d from 1..L
        # bit (d-1)
        mm = mask
        d = 1
        while mm:
            if mm & 1:
                num += d * (1 << (L - d))
                den -= (1 << (L - d))
            mm >>= 1
            d += 1
        # remaining bits zero no contribution
        if den <= 0:
            continue
        if num % den != 0:
            continue
        n = num // den
        if n < n_min or n > n_max:
            continue
        # build D
        D = [i+1 for i in range(L) if (mask >> i) & 1]
        # store minimal? first found; maybe prefer smaller max? Keep first
        if n not in results:
            results[n] = D
        count_masks += 1
    return results, time.time()-t0

if __name__ == "__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--L", type=int, default=18)
    ap.add_argument("--nmin", type=int, default=1)
    ap.add_argument("--nmax", type=int, default=100000)
    ap.add_argument("--out", required=True)
    args=ap.parse_args()
    res,t=enumerate_subsets(args.L,args.nmin,args.nmax)
    print("L",args.L,"found",len(res),"time",t)
    # coverage
    missing=[n for n in range(args.nmin,args.nmax+1) if n not in res]
    print("missing count",len(missing),"first few",missing[:20])
    os.makedirs(os.path.dirname(args.out),exist_ok=True)
    with open(args.out,"w") as f:
        for n in sorted(res):
            f.write(f"{n}\t{','.join(map(str,res[n]))}\n")
