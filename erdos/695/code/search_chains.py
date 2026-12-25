#!/usr/bin/env python3
"""Deterministic beam search for short prime chains ending in small primes.

A prime chain is p_1 < ... < p_k with p_{i+1} == 1 (mod p_i).  For height h,
M_h is the least prime ending such a chain of length h (equivalently the least
prime with Pratt-tree height >= h).  Published exact values M_1..M_22 and
published upper bounds M_23..M_28 seed the pool.  Extending the beam finds
shorter endpoints for some h and new explicit chains for h=29..36.

The search uses Miller-Rabin tests during traversal; every retained output
prime is then proved by a Pocklington certificate (see chain_tools.py).
"""
import json
import os
import sys
import time
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import chain_tools as ct

KMAX = 500
BEAM = 300
HMAX = 36

# Exact published M_h, h=1..22 (erdosproblemaday report / verified submissions)
M_EXACT = {
    1: 2, 2: 3, 3: 7, 4: 23, 5: 47, 6: 283, 7: 719, 8: 1439, 9: 2879,
    10: 34549, 11: 138197, 12: 1266767, 13: 14619833, 14: 36449279,
    15: 377982107, 16: 1432349099, 17: 22111003847, 18: 54560052479,
    19: 619108107719, 20: 7242080052479, 21: 64750853277599,
    22: 866284735109723,
}
# Best published upper bounds M_h <= bound, h=23..28 (live sources 2026-12-25)
PUBLISHED_UB = {
    23: 2957807053316399,
    24: 102340420623911299,
    25: 693027787614237463,
    26: 11989855155001502477,
    27: 167857972170021034679,
    28: 3506325202899107096567,
}
PUBLISHED_INPUT = dict(M_EXACT)
PUBLISHED_INPUT.update(PUBLISHED_UB)

SOURCES = {
    "1..14": "erdosproblemaday report 695 (2026-07-28), exact M_h table",
    "15..21": "erdosproblemaday submission rgj598 (backlands420, 2026-12-23, VERIFIED)",
    "22": "erdosproblemaday submission qpz92x (Nicolas Fernando Martini, 2026-12-25, VERIFIED)",
    "23": "OEIS A082449 b-file a(22)=2957807053316399 (greatest-prime-factor chain gives upper bound)",
    "24": "erdosproblemaday submission waifuq (David Balsa, 2026-12-23, VERIFIED) m(24); improves OEIS A082449 comment a(23)<=115504631269039577",
    "25": "OEIS A082449 comment a(24)<=693027787614237463 and submission waifuq m(25)",
    "26": "OEIS A082449 comment a(25)<=11989855155001502477",
    "27": "OEIS A082449 comment a(26)<=167857972170021034679",
    "28": "OEIS A082449 comment a(27)<=3506325202899107096567",
}


def main():
    t_start = time.time()
    pool = defaultdict(set)
    for h, p in PUBLISHED_INPUT.items():
        if not ct.is_prime(p):
            raise RuntimeError(f"published seed h={h} p={p} failed MR")
        ch = ct.extract_chain(p)
        if len(ch) != h:
            raise RuntimeError(f"seed height mismatch h={h} p={p} chainlen={len(ch)}")
        for i, q in enumerate(ch, 1):
            pool[i].add(q)
        pool[h].add(p)

    level_logs = []
    for h in range(2, HMAX + 1):
        t0 = time.time()
        src = sorted(pool[h - 1])
        cand = set(pool[h])
        tests = 0
        for q in src:
            if q == 2:
                for k in range(1, KMAX + 1):
                    p = 2 * k + 1
                    tests += 1
                    if p not in cand and ct.is_prime(p):
                        cand.add(p)
            else:
                for k in range(2, KMAX + 1, 2):
                    p = k * q + 1
                    tests += 1
                    if p not in cand and ct.is_prime(p):
                        cand.add(p)
        cand = sorted(cand)
        if len(cand) > BEAM:
            keep = set(cand[:BEAM])
            if h in PUBLISHED_INPUT:
                keep.add(PUBLISHED_INPUT[h])
            cand = sorted(keep)
        pool[h] = set(cand)
        best = min(pool[h])
        old = PUBLISHED_INPUT.get(h)
        entry = {
            "height": h,
            "source_count": len(src),
            "tests": tests,
            "pool_size": len(pool[h]),
            "best": best,
            "published": old,
            "seconds": round(time.time() - t0, 3),
        }
        level_logs.append(entry)
        print(
            f"h={h} src={len(src)} tests={tests} pool={len(pool[h])} "
            f"best={best} published={old} time={entry['seconds']:.2f}s",
            flush=True,
        )

    # Extract final chains and certificates for every height 1..HMAX.
    best_chains = []
    records = []
    for h in range(1, HMAX + 1):
        endpoint = min(pool[h])
        chain = ct.extract_chain(endpoint)
        if len(chain) != h:
            raise RuntimeError(f"final height mismatch at h={h}: endpoint={endpoint} chainlen={len(chain)}")
        if chain[-1] != endpoint:
            raise RuntimeError("endpoint not at end of extracted chain")
        certs = ct.build_pocklington_certificates(chain) if h > 1 else []
        old = PUBLISHED_INPUT.get(h)
        if h <= 22:
            status = "unchanged_exact" if endpoint == old else "MISMATCH_EXACT"
        elif old is None:
            status = "new_upper_bound"
        elif endpoint < old:
            status = "improved"
        elif endpoint == old:
            status = "unchanged_upper"
        else:
            status = "worse_than_published"
        entry = {
            "height": h,
            "endpoint": endpoint,
            "chain": chain,
            "multipliers": [(chain[i + 1] - 1) // chain[i] for i in range(h - 1)],
            "published_bound": old,
            "status": status,
            "certificates": certs,
        }
        best_chains.append(entry)
        ratio = (old / endpoint) if old else None
        records.append({
            "height": h,
            "status": status,
            "published_bound": old,
            "endpoint": endpoint,
            "improvement_factor": ratio,
        })
        print(
            f"record h={h} status={status} endpoint={endpoint} "
            f"published={old}" + (f" factor={ratio:.4f}" if ratio else ""),
            flush=True,
        )
        if status in ("MISMATCH_EXACT", "worse_than_published"):
            raise RuntimeError(f"unexpected status {status} at h={h}")

    # Save frontier metadata.
    frontier = {
        "exact_M_h": {str(k): v for k, v in M_EXACT.items()},
        "published_upper_bounds": {str(k): v for k, v in PUBLISHED_UB.items()},
        "sources": SOURCES,
        "note": "M_1..M_22 are published exact values; M_23..M_28 are published upper bounds only; M_23 is not known exactly.",
    }
    with open(os.path.join(ROOT, "results", "frontier.json"), "w") as f:
        json.dump(frontier, f, indent=2, sort_keys=True)
        f.write("\n")

    out = {
        "parameters": {"KMAX": KMAX, "BEAM": BEAM, "HMAX": HMAX},
        "level_logs": level_logs,
        "chains": best_chains,
        "seconds_total": round(time.time() - t_start, 3),
    }
    with open(os.path.join(ROOT, "results", "best_chains.json"), "w") as f:
        json.dump(out, f, indent=2, sort_keys=False)
        f.write("\n")

    # Read greedy A061092 reference terms if snapshot is present.
    greedy = {}
    bfile = os.path.join(ROOT, "results", "live", "oeis_A061092_b061092_2026-12-25.txt")
    if os.path.exists(bfile):
        with open(bfile) as f:
            for line in f:
                parts = line.split()
                if len(parts) == 2 and parts[0].isdigit():
                    greedy[int(parts[0])] = int(parts[1])

    with open(os.path.join(ROOT, "results", "records_table.tsv"), "w") as f:
        f.write("height\tstatus\tpublished_bound\tcomputed_endpoint\timprovement_factor\tgreedy_A061092_a(h)\n")
        for rec in records:
            h = rec["height"]
            ratio = rec["improvement_factor"]
            ratio_s = "" if ratio is None else f"{ratio:.6f}"
            f.write(
                f"{h}\t{rec['status']}\t{rec['published_bound']}\t{rec['endpoint']}\t"
                f"{ratio_s}\t{greedy.get(h, '')}\n"
            )

    summary = {
        "parameters": out["parameters"],
        "seconds_total": out["seconds_total"],
        "records": records,
    }
    with open(os.path.join(ROOT, "results", "search_summary.json"), "w") as f:
        json.dump(summary, f, indent=2)
        f.write("\n")

    print("SEARCH DONE", flush=True)


if __name__ == "__main__":
    main()
