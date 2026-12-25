#!/usr/bin/env python3
"""Certify FactorDB factorizations of 2^n-1 and compute exact tau(2^n-1).

For every record in results/factorizations_source.json:
  * re-check the exact product of listed factors against 2^n-1;
  * certify each distinct factor as prime or composite with PARI/GP
    isprime() (proven, flag 0), caching results in
    results/prime_certifications.json;
  * a record is exact iff every listed factor is certified prime;
  * compute tau(2^n-1) = product (e_i + 1) for exact records.

Outputs:
  results/a046801_extension.tsv         n=1213..1500 (exact values and gaps)
  results/a046801_new_contiguous_b.txt  b-file style contiguous extension
  results/prime_certifications.json     proof results and timings
  results/a401468_f_extension_b.txt     f(n)=sum_{k<=n} a(k) for n=1001..1228
  results/extension_summary.json        counts, gaps, checks, resource info

All arithmetic on products and tau is done in Python exact integers.
"""
from __future__ import annotations

import json
import os
import resource
import subprocess
import sys
import time
from pathlib import Path

BATCH_SIZE = 60
PARISIZE = 300_000_000


def load_json(path: Path):
    return json.loads(path.read_text())


def save_json_atomic(path: Path, data) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, separators=(",", ":")) + "\n")
    os.replace(tmp, path)


def parse_b_file(path: Path) -> dict[int, int]:
    out = {}
    for ln in path.read_text().splitlines():
        ln = ln.strip()
        if not ln or ln.startswith("#"):
            continue
        a, b = ln.split()
        out[int(a)] = int(b)
    return out


def gp_script(values: list[str]) -> str:
    # One line for the vector keeps GP parsing unambiguous; batches are small.
    vec = "[" + ",".join(values) + "]"
    return (
        "default(nbthreads, 1);\n"
        f"default(parisize, {PARISIZE});\n"
        "{\n"
        f"v = {vec};\n"
        "for(k=1,#v,\n"
        "  gettime();\n"
        "  r = isprime(v[k]);\n"
        "  t1 = gettime();\n"
        '  print("R ", k, " ", r, " ", t1);\n'
        ");\n"
        "}\n"
        "quit;\n"
    )


def run_gp_for_primes(values: list[str], scratch: Path, batch_id: int):
    """Return dict value -> (prime_flag, milliseconds), plus stderr text."""
    script = scratch / f"batch_{batch_id:05d}.gp"
    script.write_text(gp_script(values))
    proc = subprocess.run(
        ["gp", "-q", str(script)],
        capture_output=True,
        text=True,
        timeout=3600,
    )
    results: dict[str, tuple[bool, int]] = {}
    for line in proc.stdout.splitlines():
        parts = line.split()
        if len(parts) >= 4 and parts[0] == "R":
            idx = int(parts[1]) - 1
            flag = bool(int(parts[2]))
            ms = int(float(parts[3]))
            if 0 <= idx < len(values):
                results[values[idx]] = (flag, ms)
    err = proc.stderr.strip()
    unexpected = [
        ln
        for ln in err.splitlines()
        if ln.strip() and "new stack size" not in ln
    ]
    if proc.returncode != 0 or len(results) != len(values):
        raise RuntimeError(
            f"gp batch {batch_id} failed: rc={proc.returncode} "
            f"got={len(results)}/{len(values)} unexpected_stderr={unexpected[:5]}"
        )
    return results, unexpected


def main() -> None:
    here = Path(__file__).resolve().parent
    root = here.parent
    results_dir = root / "results"
    scratch = Path("/tmp/opencode/893/gp_batches")
    scratch.mkdir(parents=True, exist_ok=True)

    src = load_json(results_dir / "factorizations_source.json")
    cache_path = results_dir / "prime_certifications.json"
    cache = load_json(cache_path) if cache_path.exists() else {}

    records = src["records"]
    by_n = {r["n"]: r for r in records}
    print(f"source records: {len(records)} range {src['range']}")

    # Exact product re-check and collect all distinct factors.
    all_factors: set[str] = set()
    for r in records:
        prod = 1
        seen = set()
        for f, e in r["factors"]:
            if e < 1:
                raise ValueError(f"bad exponent n={r['n']} f={f} e={e}")
            if f in seen:
                raise ValueError(f"duplicate factor n={r['n']} f={f}")
            seen.add(f)
            prod *= int(f) ** e
            all_factors.add(f)
        if prod != (2 ** r["n"] - 1):
            raise ValueError(f"product mismatch for n={r['n']}")
    print(f"distinct factor candidates: {len(all_factors)}")

    pending = [f for f in all_factors if f not in cache]
    pending.sort(key=lambda s: (len(s), s))
    print(f"already certified: {len(all_factors) - len(pending)}, pending: {len(pending)}")
    sys.stdout.flush()

    t0 = time.monotonic()
    batch_id = 0
    done = 0
    for i in range(0, len(pending), BATCH_SIZE):
        batch = pending[i : i + BATCH_SIZE]
        bt = time.monotonic()
        try:
            res, unexpected = run_gp_for_primes(batch, scratch, batch_id)
        except Exception as exc:
            print(f"batch {batch_id} failed ({exc}); retrying factors individually")
            res = {}
            for j, val in enumerate(batch):
                r1, _ = run_gp_for_primes([val], scratch, 900000 + batch_id * 1000 + j)
                res.update(r1)
        dt = time.monotonic() - bt
        for val, (flag, ms) in res.items():
            cache[val] = {
                "prime": flag,
                "ms": ms,
                "digits": len(val),
                "method": "PARI/GP isprime(value) flag=0 (proven)",
            }
        save_json_atomic(cache_path, cache)
        done += len(batch)
        batch_id += 1
        max_batch_digits = max(len(v) for v in batch)
        nprime = sum(1 for v in batch if cache[v]["prime"])
        print(
            f"batch {batch_id:03d}: +{len(batch)} factors "
            f"({nprime} prime, {len(batch)-nprime} composite) "
            f"max_digits={max_batch_digits} wall={dt:.1f}s "
            f"progress={done}/{len(pending)}"
        )
        sys.stdout.flush()

    wall_cert = time.monotonic() - t0
    child_rss_kb = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    print(
        f"certification finished: wall={wall_cert:.1f}s "
        f"child_max_rss_kb={child_rss_kb}"
    )

    # Classify records and compute tau.
    exact: dict[int, int] = {}
    gap_info = {}
    for r in records:
        n = r["n"]
        nonprime = [f for f, _ in r["factors"] if not cache[f]["prime"]]
        if nonprime:
            gap_info[n] = {
                "status_source": r["status"],
                "composite_factors": len(nonprime),
                "composite_factor_digits": sorted(
                    (len(f) for f in nonprime), reverse=True
                ),
            }
            continue
        tau = 1
        for f, e in r["factors"]:
            tau *= e + 1
        exact[n] = tau

    # Validate the prefix block 1200..1212 against the OEIS b-file.
    b_a = parse_b_file(results_dir / "live" / "oeis_b.txt")
    prefix_ns = list(range(1200, 1213))
    prefix_ok = True
    for n in prefix_ns:
        if n not in exact:
            print(f"ERROR: prefix n={n} not exact")
            prefix_ok = False
        elif exact[n] != b_a[n]:
            print(f"ERROR: b-file mismatch n={n}: got {exact[n]} expected {b_a[n]}")
            prefix_ok = False
    if not prefix_ok:
        raise SystemExit(1)
    print(
        "prefix check 1200..1212 against OEIS b-file: ALL MATCH "
        f"(a(1212)={exact[1212]})"
    )

    # Write the extension table n=1213..1500.
    ext_lo, ext_hi = 1213, 1500
    rows = ["n\tstatus\texact\ttau\tdistinct_primes\tmax_prime_digits\tcomposite_factor_digits"]
    exact_count = 0
    gap_count = 0
    for n in range(ext_lo, ext_hi + 1):
        r = by_n[n]
        if n in exact:
            exact_count += 1
            facs = r["factors"]
            maxd = max(len(f) for f, _ in facs)
            rows.append(
                f"{n}\t{r['status']}\t1\t{exact[n]}\t{len(facs)}\t{maxd}\t"
            )
        else:
            gap_count += 1
            gi = gap_info[n]
            rows.append(
                f"{n}\t{r['status']}\t0\t\t\t\t"
                + ",".join(str(x) for x in gi["composite_factor_digits"])
            )
    (results_dir / "a046801_extension.tsv").write_text("\n".join(rows) + "\n")

    # Contiguous run from 1213.
    contiguous_end = 1212
    n = 1213
    while n in exact:
        contiguous_end = n
        n += 1
    contig_lines = [f"{k} {exact[k]}" for k in range(1213, contiguous_end + 1)]
    (results_dir / "a046801_new_contiguous_b.txt").write_text(
        "\n".join(contig_lines) + "\n"
    )

    # f(n) = sum_{k<=n} a(k) extension beyond the A401468 b-file (ends at 1000).
    b_f = parse_b_file(results_dir / "live" / "oeis_A401468_b.txt")
    a_values = {k: b_a[k] for k in range(1, 1213)}
    for k in range(1213, contiguous_end + 1):
        a_values[k] = exact[k]
    f_vals = {}
    s = 0
    for k in range(1, contiguous_end + 1):
        s += a_values[k]
        f_vals[k] = s
    for k in range(1, 1001):
        if f_vals[k] != b_f[k]:
            raise SystemExit(f"A401468 mismatch at n={k}: {f_vals[k]} vs {b_f[k]}")
    print("A401468 b-file prefix check 1..1000: ALL MATCH")
    f_ext_lines = [f"{k} {f_vals[k]}" for k in range(1001, contiguous_end + 1)]
    (results_dir / "a401468_f_extension_b.txt").write_text(
        "\n".join(f_ext_lines) + "\n"
    )

    # Numeric check of the known uniform bound f(2n)/f(n) > 2 for n<=614.
    min_ratio = None
    min_n = None
    for k in range(1, 615):
        num = f_vals[2 * k]
        den = f_vals[k]
        ratio = num / den
        if min_ratio is None or ratio < min_ratio:
            min_ratio = ratio
            min_n = k
        if not (num > 2 * den):
            raise SystemExit(f"ratio bound failed at n={k}")
    print(
        f"numeric f(2n)/f(n)>2 for n=1..614: ALL TRUE "
        f"(min ratio {min_ratio:.6f} at n={min_n})"
    )

    summary = {
        "checked_utc": "2026-12-25",
        "extension_range": [ext_lo, ext_hi],
        "extension_total": ext_hi - ext_lo + 1,
        "extension_exact": exact_count,
        "extension_gaps": gap_count,
        "gap_ns": sorted(n for n in gap_info if ext_lo <= n <= ext_hi),
        "contiguous_extension": [1213, contiguous_end],
        "contiguous_terms": contiguous_end - 1212,
        "prefix_1200_1212_matches_oeis": True,
        "a401468_prefix_1_1000_matches_oeis": True,
        "a401468_extension_range": [1001, contiguous_end],
        "ratio_bound_n_range": [1, 614],
        "ratio_min": round(min_ratio, 6),
        "ratio_min_n": min_n,
        "unique_factor_candidates": len(all_factors),
        "unique_factors_prime": sum(1 for f in all_factors if cache[f]["prime"]),
        "unique_factors_composite": sum(
            1 for f in all_factors if not cache[f]["prime"]
        ),
        "certification_wall_seconds": round(wall_cert, 1),
        "gp_child_max_rss_kb": child_rss_kb,
        "total_wall_seconds": round(time.monotonic() - t0, 1),
    }
    save_json_atomic(results_dir / "extension_summary.json", summary)
    print("summary:", json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
