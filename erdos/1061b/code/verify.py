#!/usr/bin/env python3
"""Independent verification helpers for Erdos #1061 S(x)."""
import argparse, random, sys

def sigma_trial(n):
    s = 0
    i = 1
    while i * i <= n:
        if n % i == 0:
            s += i
            if i != n // i:
                s += n // i
        i += 1
    return s

def per_n_count(n):
    sn = sigma_trial(n)
    c = 0
    for a in range(1, n):
        if sigma_trial(a) + sigma_trial(n - a) == sn:
            c += 1
    return c

def S_brute(X):
    return sum(per_n_count(n) for n in range(2, X + 1))

def read_cnt(path):
    with open(path) as f:
        return [int(x) for x in f if x.strip() != ""]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--small-X", type=int, default=200)
    ap.add_argument("--prefix-a", default="results/cnt_5000000.txt")
    ap.add_argument("--prefix-b", default="../1061/results/cnt_2000000.txt")
    ap.add_argument("--prefix-n", type=int, default=2000000)
    args = ap.parse_args()

    # 1. brute force small
    print("brute S(%d)=%d" % (args.small_X, S_brute(args.small_X)))
    # spot per-n
    for n in [3, 8, 9, 10, 31, 32]:
        print("n=%d count=%d" % (n, per_n_count(n)))

    # 2. prefix equality
    try:
        a = read_cnt(args.prefix_a)[:args.prefix_n]
        b = read_cnt(args.prefix_b)
        if len(b) < args.prefix_n:
            print("prefix-b too short: %d" % len(b)); sys.exit(1)
        b = b[:args.prefix_n]
        mism = sum(1 for x, y in zip(a, b) if x != y)
        print("prefix mismatches (first %d): %d" % (args.prefix_n, mism))
        if mism:
            sys.exit(1)
        # cumulative
        sa = sum(a)
        print("cumulative prefix S(%d)=%d" % (args.prefix_n, sa))
    except FileNotFoundError as e:
        print("skip prefix check: %s" % e)

if __name__ == "__main__":
    main()
