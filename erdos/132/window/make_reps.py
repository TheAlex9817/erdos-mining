#!/usr/bin/env python3
"""Enumerate the k=5 lens covering set and save gauge representatives.

The covering set is lens.enumerate_cases(5) (every gauge orbit appears at
least once).  It is deduplicated here with the coarse invariant
lens.canon_key, so the saved list is a superset of orbit representatives
(duplicates are harmless: the exact orbit count is Burnside's 111,949,
computed independently in counts.py).
"""
import pickle, time
import lens

def main():
    k = 5; n = 2 * k; target = [n + 1] * (k - 1)
    t0 = time.time()
    cases = lens.enumerate_cases(k, target=target)
    t1 = time.time()
    print(f"covering set: {len(cases)} cases  ({t1-t0:.0f}s)", flush=True)
    seen = set(); reps = []
    for c in cases:
        key = lens.canon_key(c)
        if key in seen:
            continue
        seen.add(key); reps.append(c)
    t2 = time.time()
    print(f"coarse dedup: {len(reps)} reps  ({t2-t1:.0f}s)", flush=True)
    with open("reps_k5.pkl", "wb") as f:
        pickle.dump(reps, f)
    print(f"saved reps_k5.pkl ({len(reps)} cases)  total {time.time()-t0:.0f}s", flush=True)

if __name__ == "__main__":
    main()
