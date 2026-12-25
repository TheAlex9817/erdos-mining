#!/usr/bin/env python3
"""Independent structural/cross-source verification for the Erdos #932 package.

Checks:
  1. Formatting, sorting, uniqueness and range of every produced term file.
  2. Equality of the independently recomputed census with the published prior list
     in all overlapping ranges (prefix < 2*10^10 and four 10^9 windows).
  3. All checkpoints / prime counts, including published pi(X) values.
  4. New certified block [10^12, 1.01*10^12): count, endpoints, range, max k/gap.
  5. Independent Miller-Rabin + trial-division enumeration windows vs census.
  6. OEIS b-files A387863/A387864 consistency with the census prefix.
  7. Live-source parse flags (first-ruby condition, statements, frontier).
  8. Independent verifier logs (all listed terms from definition: 0 bad).
Writes results/verification_summary.json and prints a PASS/FAIL log.
"""
from __future__ import annotations
import gzip, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results"
LOGS = ROOT / "logs"
LIVE = LOGS / "live_sources"
checks = []

def check(name, cond, detail=""):
    checks.append({"check": name, "pass": bool(cond), "detail": detail})
    if not cond:
        print(f"FAIL {name}: {detail}")
    else:
        print(f"PASS {name}: {detail}")

def load_terms(path: Path):
    terms = []
    for i, line in enumerate(path.read_text().splitlines(), 1):
        parts = line.split()
        if len(parts) != 3:
            raise ValueError(f"{path}:{i}: bad line")
        p, g, k = map(int, parts)
        terms.append((p, g, k))
    return terms

def in_range_filter(terms, lo, hi):
    return [t for t in terms if lo <= t[0] < hi]

def parse_checkpoints(path: Path):
    d = {}
    for line in path.read_text().splitlines():
        m = re.match(r"CHECKPOINT (\d+) good=(\d+) primes=(\d+)", line)
        if m:
            x, good, primes = map(int, m.groups())
            d[x] = (good, primes)
    return d

def parse_total(path: Path):
    t = path.read_text()
    tg = re.search(r"TOTAL_GOOD (\d+)", t)
    pr = re.search(r"PRIMES_IN_RANGE (\d+)", t)
    mg = re.search(r"MAX_GAP (\d+) AT_P (\d+)", t)
    mq = re.search(r"MAX_QUAL (\d+) AT_P (\d+)", t)
    return {
        "good": int(tg.group(1)) if tg else None,
        "primes": int(pr.group(1)) if pr else None,
        "max_gap": (int(mg.group(1)), int(mg.group(2))) if mg else None,
        "max_qual": (int(mq.group(1)), int(mq.group(2))) if mq else None,
    }

# 1. load term files
prefix = load_terms(RES / "prefix_terms_2e10.txt")
newblk = load_terms(RES / "new_block_1010e9_terms.txt")
WIN = {
    "win_5e10": (50000000000, 51000000000, 435),
    "win_2e11": (200000000000, 201000000000, 144),
    "win_5e11": (500000000000, 501000000000, 55),
    "win_999e9": (999000000000, 1000000000000, 69),
}
winterms = {k: load_terms(RES / f"{k}_terms.txt") for k in WIN}

for name, terms, lo, hi in (
    [("prefix", prefix, 0, 20000000000),
     ("new_block", newblk, 1000000000000, 1010000000000)] +
    [(k, winterms[k], v[0], v[1]) for k, v in WIN.items()]
):
    check(f"{name}_sorted_unique", all(terms[i][0] < terms[i+1][0] for i in range(len(terms)-1)),
          f"{len(terms)} terms")
    check(f"{name}_range", all(lo <= p < hi for p, g, k in terms),
          f"all in [{lo},{hi})")
    check(f"{name}_valid_shape", all(g >= 2 and k >= 2 for p, g, k in terms),
          "g>=2, k>=2")

# 2. reference prior list comparisons
with gzip.open(RES / "reference_prior" / "terms_below_1e12.txt.gz", "rt") as f:
    prior = [tuple(map(int, l.split())) for l in f if l.strip()]
check("prior_count", len(prior) == 166597, f"{len(prior)}")
prior_prefix = in_range_filter(prior, 0, 20000000000)
check("prefix_equals_prior_prefix", prefix == prior_prefix,
      f"{len(prefix)} vs {len(prior_prefix)}")
check("prefix_count", len(prefix) == 58312, f"{len(prefix)}")
for tag, (lo, hi, exp_count) in WIN.items():
    ref = in_range_filter(prior, lo, hi)
    check(f"{tag}_count", len(winterms[tag]) == exp_count, f"{len(winterms[tag])}")
    check(f"{tag}_equals_prior", winterms[tag] == ref,
          f"match={winterms[tag] == ref} prior_n={len(ref)}")

# 3. checkpoints
cp_prefix = parse_checkpoints(LOGS / "prefix_stdout.txt")
exp_prefix = {
    100000000: (9587, 5761455),
    1000000000: (22369, 50847534),
    10000000000: (47404, 455052511),
    20000000000: (58312, 882206716),
}
for x, val in exp_prefix.items():
    check(f"prefix_checkpoint_{x}", cp_prefix.get(x) == val,
          f"got={cp_prefix.get(x)} expected={val}")
xs = sorted(cp_prefix)
check("prefix_checkpoints_monotonic",
      all(cp_prefix[x][0] <= cp_prefix[y][0] and cp_prefix[x][1] < cp_prefix[y][1]
          for x, y in zip(xs, xs[1:])),
      f"{len(xs)} checkpoints")
block1 = cp_prefix[20000000000][0] - cp_prefix[10000000000][0]
check("prefix_second_1e10_block_count", block1 == 10908, f"{block1}")

pref_tot = parse_total(LOGS / "prefix_stdout.txt")
check("prefix_total", pref_tot["good"] == 58312 and pref_tot["primes"] == 882206716,
      str(pref_tot))
check("prefix_max_qual_10_at_31397", pref_tot["max_qual"] == (10, 31397),
      str(pref_tot["max_qual"]))
check("prefix_max_gap_382", pref_tot["max_gap"] == (382, 10726904659),
      str(pref_tot["max_gap"]))
new_tot = parse_total(LOGS / "newblock_stdout.txt")
check("newblock_total", new_tot["good"] == 386 and new_tot["primes"] == 361840208,
      str(new_tot))
cp_new = parse_checkpoints(LOGS / "newblock_stdout.txt")
exp_new_counts = [35, 76, 118, 148, 192, 231, 270, 303, 348, 386]
got_new = [cp_new[1000000000000 + (i + 1) * 1000000000][0] for i in range(10)]
check("newblock_1e9_checkpoints", got_new == exp_new_counts, str(got_new))

# 4. new block properties
check("newblock_count", len(newblk) == 386, f"{len(newblk)}")
check("newblock_first", newblk[0] == (1000000888771, 178, 2), str(newblk[0]))
check("newblock_last", newblk[-1] == (1009998079999, 174, 2), str(newblk[-1]))
check("newblock_max_k", max(t[2] for t in newblk) == 3, f"max_k={max(t[2] for t in newblk)}")
check("newblock_max_qual_record", new_tot["max_qual"] == (3, 1001522264411),
      str(new_tot["max_qual"]))
check("newblock_max_gap_record", new_tot["max_gap"] == (462, 1001473527781),
      str(new_tot["max_gap"]))
check("newblock_no_overlap_prior", all(t[0] >= 1000000000000 for t in newblk) and
      all(t[0] < 1000000000000 for t in prior),
      "prior max below 1e12; new min >= 1e12")

# 5. independent enumeration windows vs census
ENUMS = [
    ("0_3e6", 0, 3000000, "prefix", 2064, 216816),
    ("1e10_10m", 10000000000, 10010000000, "prefix", 9, 434650),
    ("1999e8_10m", 19990000000, 20000000000, "prefix", 7, 421432),
    ("1e12_10m", 1000000000000, 1000010000000, "new", 1, 361726),
    ("endnew_10m", 1009990000000, 1010000000000, "new", 1, 362162),
]
for tag, lo, hi, src, expn, expprimes in ENUMS:
    enum_terms = load_terms(RES / f"indep_enum_{tag}.txt")
    src_terms = prefix if src == "prefix" else newblk
    ref = in_range_filter(src_terms, lo, hi)
    check(f"enum_{tag}_match", enum_terms == ref and len(enum_terms) == expn,
          f"n={len(enum_terms)} expected={expn}")
    stderr = (LOGS / f"indep_enum_{tag}_stderr.txt").read_text()
    m = re.search(r"ENUM_TOTAL_GOOD (\d+) PRIMES (\d+)", stderr)
    check(f"enum_{tag}_counts", bool(m) and int(m.group(1)) == expn and
          int(m.group(2)) == expprimes,
          f"got={m.groups() if m else None} expected=({expn},{expprimes})")

# parse window census check log
wlog = (LOGS / "window_census_check.txt").read_text()
blocks = re.split(r"=== (\S+) \[(\d+),(\d+)\)\n", wlog)
for i in range(1, len(blocks), 4):
    tag, lo, hi, body = blocks[i], int(blocks[i+1]), int(blocks[i+2]), blocks[i+3]
    cg = re.search(r"CENSUS TOTAL_GOOD (\d+)", body)
    cp = re.search(r"CENSUS PRIMES_IN_RANGE (\d+)", body)
    ig = re.search(r"INDEP ENUM_TOTAL_GOOD (\d+) PRIMES (\d+)", body)
    check(f"window_census_indep_{tag}",
          bool(cg and cp and ig) and cg.group(1) == ig.group(1) and cp.group(1) == ig.group(2),
          f"census=({cg.group(1) if cg else None},{cp.group(1) if cp else None}) "
          f"indep=({ig.group(1) if ig else None},{ig.group(2) if ig else None})")

# 6. OEIS b-files
b863 = [int(l.split()[1]) for l in (LIVE / "b387863.txt").read_text().splitlines() if l.strip()]
b864 = [int(l.split()[1]) for l in (LIVE / "b387864.txt").read_text().splitlines() if l.strip()]
check("oeis_b863_count", len(b863) == 10000, f"{len(b863)}")
check("oeis_b864_count", len(b864) == 10000, f"{len(b864)}")
check("oeis_b863_prefix_match", [p for p, g, k in prefix[:10000]] == b863,
      f"first={b863[0]} last={b863[-1]}")
# verify first 100 b864 indices against a simple prime sieve
limit = max(b863[:100]) + 10
sieve = bytearray(b"\x01") * (limit + 1)
sieve[0:2] = b"\x00\x00"
for i in range(2, int(limit ** 0.5) + 1):
    if sieve[i]:
        sieve[i*i:limit+1:i] = b"\x00" * (((limit - i*i) // i) + 1)
primes = [i for i in range(2, limit + 1) if sieve[i]]
pi = {p: idx + 1 for idx, p in enumerate(primes)}
ok100 = all(pi.get(b863[i]) == b864[i] for i in range(100))
check("oeis_b864_first100_index_relation", ok100,
      "A387864(n)=PrimePi(A387863(n)) for n=1..100")

# 7. live sources JSON
live_json = json.loads((RES / "live_sources.json").read_text())
check("live_mathmining_first_ruby", live_json["mathmining"]["first_ruby_condition_holds"] and
      live_json["mathmining"]["problem_932_in_noorig_keys"] is False and
      live_json["mathmining"]["thealex9817_rows_for_932"] == [],
      f"rows932={len(live_json['mathmining']['rows_for_932'])}")
check("live_statement_present", live_json["erdosproblems"]["statement_present"] and
      live_json["erdosproblems"]["formalised_statement_yes"] and
      live_json["formal_conjectures_932"]["theorem_erdos_932"],
      "erdosproblems + FormalConjectures")
check("live_submission_frontier", live_json["submission_5c96ef"]["count_166597"] and
      live_json["submission_5c96ef"]["verdict_partial"] and
      live_json["submission_5c96ef"]["list_below_1e12_claim"],
      "backlands420 PARTIAL; complete only below 1e10 + four windows")
check("live_open_status", live_json["erdosproblemaday_problem"]["status_open"] and
      live_json["erdosproblemaday_report"]["skipped"],
      "erdosproblemaday OPEN; site report skipped")

# 8. independent verifier logs
vt = (LOGS / "verify_terms.log").read_text()
check("independent_terms_log", "VERIFY_TERMS_TOTAL 59401 BAD 0" in vt,
      re.search(r"VERIFY_TERMS_TOTAL.*", vt).group(0) if "VERIFY_TERMS_TOTAL" in vt else "missing")
vp = (LOGS / "verify_prior_terms.log").read_text()
check("independent_prior_terms_log", "VERIFY_TERMS_TOTAL 166597 BAD 0" in vp,
      re.search(r"VERIFY_TERMS_TOTAL.*", vp).group(0) if "VERIFY_TERMS_TOTAL" in vp else "missing")

bad = [c for c in checks if not c["pass"]]
summary = {
    "all_checks_passed": len(bad) == 0,
    "check_count": len(checks),
    "failed": bad,
    "checks": checks,
    "key_numbers": {
        "prefix_terms_below_2e10": len(prefix),
        "new_block_terms_1e12_to_1p01e12": len(newblk),
        "new_block_first": list(newblk[0]),
        "new_block_last": list(newblk[-1]),
        "prior_terms_below_1e12": len(prior),
        "derived_terms_below_1p01e12_given_prior": len(prior) + len(newblk),
        "windows": {k: len(v) for k, v in winterms.items()},
    },
}
(RES / "verification_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
print(f"\nTOTAL CHECKS {len(checks)} PASSED {len(checks)-len(bad)} FAILED {len(bad)}")
print("ALL CHECKS PASSED" if not bad else "CHECKS FAILED")
sys.exit(0 if not bad else 1)
