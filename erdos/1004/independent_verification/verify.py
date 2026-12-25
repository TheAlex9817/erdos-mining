"""Independent verification for A079008 prefix and new values."""
import json, sys

OEIS_PREFIX = {
1:1,2:2,3:5,4:11,5:11,6:17,7:17,8:37,9:46,10:46,
11:112,12:112,13:123,14:149,15:149,16:149,17:257,18:257,19:257,20:257,
21:257,22:257,23:257,24:261,25:658,26:658,27:685,28:741,29:741,30:1359,
31:1359,32:1359,33:1359,34:1359,35:1359,36:1359,37:1359,38:1359,39:1359,
40:1359,41:1359,42:1359,43:1359,44:1359,45:1359,46:4097,47:4097,48:4097,
49:4097,50:4097,
}

def phi(n):
    # Euler totient by trial division
    result = n
    m = n
    d = 2
    while d * d <= m:
        if m % d == 0:
            while m % d == 0:
                m //= d
            result -= result // d
        d += 1 if d == 2 else 2
    if m > 1:
        result -= result // m
    return result

def window_distinct(k, n):
    vals = [phi(k + i) for i in range(n)]
    return len(set(vals)) == n, vals

def main():
    # load computed values
    path = sys.argv[1] if len(sys.argv) > 1 else "results/a079008_values.tsv"
    vals = {}
    with open(path) as f:
        header = f.readline()
        for line in f:
            line=line.strip()
            if not line: continue
            n,k = line.split()
            vals[int(n)] = int(k)
    # prefix compare
    mism = 0
    for n in range(1,51):
        if vals.get(n) != OEIS_PREFIX[n]:
            mism += 1
            print("MISMATCH", n, vals.get(n), OEIS_PREFIX[n])
    print("prefix_mismatches", mism)
    # verify new values 51..100
    bad = 0
    for n in range(51,101):
        k = vals[n]
        ok, vs = window_distinct(k, n)
        if not ok:
            bad += 1
            print("NOT distinct", n, k)
        # minimality: k-1 window (if k>1) must not be all distinct
        if k > 1:
            ok2, _ = window_distinct(k-1, n)
            if ok2:
                bad += 1
                print("MINIMALITY FAIL", n, k)
    print("new_values_checked", 50, "bad", bad)
    # monotonicity
    prev = None
    nonmon = 0
    for n in sorted(vals):
        if prev is not None and vals[n] < prev:
            nonmon += 1
            print("NONMONOTONIC", n)
        prev = vals[n]
    print("monotonic_violations", nonmon)
    print("max_n", max(vals), "max_k", vals[max(vals)])

if __name__ == "__main__":
    main()
