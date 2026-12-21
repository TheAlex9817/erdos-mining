#!/usr/bin/env python3
"""Measure the exact lens branch and bound on a random sample of k=5 reps.

Usage: python3 measure_k5.py [cap] [eps_bits] [sample] [seed]
For each sampled representative: bb_case with the forced profile
(1,11,11,11,11) (target [11,11,11,11]).  Reports nodes, capped cases,
survivors and seconds per case.
"""
import pickle, random, sys, time
import lens

def main():
    cap = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    eps = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    sample = int(sys.argv[3]) if len(sys.argv) > 3 else 50
    seed = int(sys.argv[4]) if len(sys.argv) > 4 else 132
    reps = pickle.load(open("reps_k5.pkl", "rb"))
    rng = random.Random(seed)
    chosen = rng.sample(reps, min(sample, len(reps)))
    target = [11] * 4
    tot_nodes = 0; caps = 0; surv = 0
    per = []
    t0 = time.time()
    for idx, c in enumerate(chosen):
        t1 = time.time()
        nodes, s = lens.bb_case(list(c), target, cap=cap, eps_bits=eps)
        dt = time.time() - t1
        per.append(dt)
        tot_nodes += nodes
        if s is None:
            caps += 1
        elif s:
            surv += 1
        print(f"case {idx}: nodes={nodes} {dt:.2f}s caps={caps} surv={surv}", flush=True)
    el = time.time() - t0
    per.sort()
    print(f"SUMMARY sample={len(chosen)} cap={cap} eps_bits={eps} nodes={tot_nodes} "
          f"caps={caps} survivors={surv} mean={el/len(chosen):.2f}s "
          f"median={per[len(per)//2]:.2f}s max={per[-1]:.2f}s elapsed={el:.1f}s")

if __name__ == "__main__":
    main()
