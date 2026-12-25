#!/usr/bin/env python3
"""Parse locally saved live sources for Erdos problem #932 and record the frontier.

Reads saved responses under --live-dir (default: logs/live_sources), writes
results/live_sources.json, prints logs/source_checks.txt style report to stdout.
"""
from __future__ import annotations
import argparse, gzip, hashlib, html, json, re
from pathlib import Path

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def stripped_text(raw: str) -> str:
    t = re.sub(r"<script.*?</script>", " ", raw, flags=re.S | re.I)
    t = re.sub(r"<style.*?</style>", " ", t, flags=re.S | re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    t = html.unescape(t)
    return re.sub(r"\s+", " ", t).strip()

def parse_mathmining(raw: str) -> dict:
    m = re.search(r"const RAW=`(.*?)`", raw, flags=re.S)
    rows = [r.split("|") for r in m.group(1).split("\n") if r.strip()] if m else []
    m2 = re.search(r"const NOORIG=(\{.*?\});", raw, flags=re.S)
    noorig = json.loads(m2.group(1)) if m2 else {}
    rows932 = [
        {"slug": r[0], "problem": r[1], "date": r[2], "player": r[3],
         "claimed": r[4], "verdict": r[5] if len(r) > 5 else None,
         "in_noorig": r[0] in noorig, "noorig_reason": noorig.get(r[0])}
        for r in rows if len(r) >= 5 and r[1] == "932"
    ]
    alex_rows = [r for r in rows if len(r) >= 4 and r[3] == "thealex9817"]
    alex_932 = [r for r in alex_rows if len(r) >= 2 and r[1] == "932"]
    return {
        "raw_row_count": len(rows),
        "noorig_key_count": len(noorig),
        "rows_for_932": rows932,
        "problem_932_in_noorig_keys": any(k == "932" for k in noorig),
        "any_noorig_value_mentions_932": [k for k, v in noorig.items() if "932" in str(v)],
        "thealex9817_rows_total": len(alex_rows),
        "thealex9817_rows_for_932": alex_932,
        "first_ruby_condition_holds": (not any(k == "932" for k in noorig)
                                       and not any("932" in str(v) for v in noorig.values())
                                       and len(alex_932) == 0),
    }

def parse_erdosproblems(raw: str) -> dict:
    t = stripped_text(raw)
    links = sorted(set(re.findall(r'href="([^"]+)"', raw)))
    return {
        "statement_present": ("For infinitely many $r$ there are at least two integers" in t
                              and "all of whose prime factors are" in t),
        "a_priori_thought_present": "Erdős thought this was true but that there are very few such" in t,
        "density_zero_at_least_one": "density of $r$ such that at least one such $n$ exist is $0$" in t,
        "last_edited_20_dec_2026": "This page was last edited 20 December 2026" in t,
        "formalised_statement_yes": "Formalised statement? Yes" in t,
        "oeis_links": [u for u in links if "oeis.org" in u],
        "comments_9": "Comments (9)" in t,
        "proof_claims_0": "Proof claims (0)" in t,
    }

def parse_epday(raw: str) -> dict:
    t = stripped_text(raw)
    return {
        "title_present": "Erdős Problem #932: Smooth numbers in prime gaps" in t,
        "status_open": "OPEN" in t and "No proof or disproof is known" in t,
        "database_updated_2025_08_31": "database updated 2025-08-31" in t,
        "working_report_skipped": "WORKING REPORT BY THIS SITE" in t and "SKIPPED" in t,
        "submission_3xqnac_listed": "submission/3xqnac" in raw,
        "submission_5c96ef_listed": "submission/5c96ef" in raw,
    }

def parse_report(raw: str) -> dict:
    t = stripped_text(raw)
    return {
        "skipped": "SKIPPED" in t,
        "reason_page_had_other_work": "claimed proof or a listed worker" in t,
        "no_independent_attempt": "no attempt was made" in t,
    }

def parse_sub_5c96ef(raw: str) -> dict:
    t = stripped_text(raw)
    found = {}
    for key, pat in {
        "verdict_partial": "Verdict: PARTIAL",
        "count_166597": "166,597",
        "list_below_1e12_claim": "complete below 10^10" in t and "four windows above" in t,
        "count_9587": "9,587",
        "count_22369": "22,369",
        "count_47404": "47,404",
        "count_91959": "91,959",
        "count_110778": "110,778",
        "count_140423": "140,423",
        "last_block_439": "439 in the last block",
        "windows_435_144_55_69": all(x in t for x in ["435", "144", "55", "69"]),
        "max_gap_540": "max gap met 540",
        "last_good_999954656971": "999,954,656,971",
        "record_10_at_31397": "10 at p = 31,397",
        "pi_1e12": "37,607,912,018",
        "repo_link": "github.com/backlands420/erdos-932-census-1e12" in t,
    }.items():
        found[key] = bool(pat) if isinstance(pat, bool) else pat in t
    return found

def parse_sub_3xqnac(raw: str) -> dict:
    t = stripped_text(raw)
    return {
        "verdict_partial": "Verdict: PARTIAL" in t,
        "counts_to_1e11": all(x in t for x in ["9,587", "22,369", "47,404", "91,959"]),
        "largest_found_99998509627": "99,998,509,627" in t,
        "record_10_at_31397": "10 integers after p = 31,397" in t,
        "code_unpublished": "unpublished code" in t,
    }

def parse_formal(raw: str) -> dict:
    return {
        "theorem_erdos_932": "theorem erdos_932 :" in raw,
        "filter_maxPrimeFac_statement": "m.maxPrimeFac < r.succ.nth Nat.Prime - r.nth Nat.Prime" in raw,
        "card_at_least_two": "2 ≤ (Finset.Ioo" in raw,
        "infinite_set": ".Infinite := by" in raw,
        "variant_one_le_density_zero": "erdos_932.variants.one_le" in raw and ".HasDensity 0" in raw,
        "category_research_open": "category research open" in raw,
    }

def read_bfile(path: Path):
    rows = []
    for line in path.read_text().splitlines():
        parts = line.split()
        if len(parts) >= 2:
            rows.append((int(parts[0]), int(parts[1])))
    return rows

def parse_prior(ref: Path) -> dict:
    blocks = []
    for i in range(10):
        p = ref / f"g932_blocks_{i}.txt"
        if p.exists():
            rows = []
            for line in p.read_text().splitlines():
                m = re.match(r"BLOCK (\d+) (\d+) terms (\d+) primes (\d+) cum_terms (\d+) cum_primes (\d+)", line)
                if m:
                    rows.append(list(map(int, m.groups())))
            blocks.append({"file": p.name, "rows": rows})
    terms_gz = ref / "terms_below_1e12.txt.gz"
    count = 0; first = None; last = None
    if terms_gz.exists():
        with gzip.open(terms_gz, "rt") as f:
            for line in f:
                parts = line.split()
                if len(parts) == 3:
                    t = tuple(map(int, parts))
                    if first is None: first = t
                    last = t; count += 1
    commit = {}
    cj = ref / "commit_main.json"
    if cj.exists():
        try:
            d = json.loads(cj.read_text())
            commit = {"sha": d.get("sha"),
                      "committer_date": d.get("commit", {}).get("committer", {}).get("date"),
                      "message": d.get("commit", {}).get("message")}
        except Exception:
            pass
    return {
        "blocks_files": blocks,
        "terms_below_1e12_count": count,
        "terms_first": first,
        "terms_last": last,
        "commit": commit,
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--live-dir", default="logs/live_sources")
    ap.add_argument("--reference-dir", default="results/reference_prior")
    ap.add_argument("--json-out", default="results/live_sources.json")
    args = ap.parse_args()
    live = Path(args.live_dir)
    def read(name):
        p = live / name
        return p.read_text(errors="replace") if p.exists() else ""
    out = {"live_dir": str(live), "files": {}}
    for p in sorted(live.iterdir()):
        if p.is_file():
            out["files"][p.name] = {"bytes": p.stat().st_size, "sha256": sha256_file(p)}
    mm = read("mathmining.html")
    out["mathmining"] = parse_mathmining(mm)
    out["erdosproblems"] = parse_erdosproblems(read("erdosproblems_932.html"))
    out["erdosproblemaday_problem"] = parse_epday(read("epday_932.html"))
    out["erdosproblemaday_report"] = parse_report(read("report_932.html"))
    out["submission_5c96ef"] = parse_sub_5c96ef(read("sub_5c96ef.html"))
    out["submission_3xqnac"] = parse_sub_3xqnac(read("sub_3xqnac.html"))
    out["formal_conjectures_932"] = parse_formal(read("formal_932.lean"))
    b863 = read_bfile(live / "b387863.txt") if (live / "b387863.txt").exists() else []
    b864 = read_bfile(live / "b387864.txt") if (live / "b387864.txt").exists() else []
    out["oeis_b387863"] = {"count": len(b863), "first_10": [v for _, v in b863[:10]],
                           "last": b863[-1] if b863 else None}
    out["oeis_b387864"] = {"count": len(b864), "first_10": [v for _, v in b864[:10]],
                           "last": b864[-1] if b864 else None}
    o863_raw = read("oeis_A387863.html")
    o864_raw = read("oeis_A387864.html")
    o863 = stripped_text(o863_raw)
    o864 = stripped_text(o864_raw)
    out["oeis_pages"] = {
        "A387863_name_present": "Primes p for which there are at least two integers" in o863_raw,
        "A387864_name_present": "Numbers r for which there are at least two integers" in o864_raw,
        "A387863_links_problem_932": "erdosproblems.com/932" in o863_raw,
        "A387864_links_problem_932": "erdosproblems.com/932" in o864_raw,
        "A387863_example_7_8_9": "8 and 9" in o863_raw and "7 and 11" in o863_raw,
        "A387864_example_4": "4 is a term" in o864_raw,
    }
    out["reference_prior"] = parse_prior(Path(args.reference_dir))
    Path(args.json_out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.json_out).write_text(json.dumps(out, indent=2) + "\n")
    # Human-readable report
    print("SOURCE CHECK REPORT (problem 932)")
    for name, info in out["files"].items():
        print(f"FILE {name} bytes={info['bytes']} sha256={info['sha256']}")
    mmr = out["mathmining"]
    print("MATHMINING raw_rows=%d noorig_keys=%d in_noorig=%s noorig_mentions=%s" % (
        mmr["raw_row_count"], mmr["noorig_key_count"],
        mmr["problem_932_in_noorig_keys"], mmr["any_noorig_value_mentions_932"]))
    print("MATHMINING rows_for_932=%s" % (mmr["rows_for_932"],))
    print("MATHMINING thealex9817_rows_total=%d rows_for_932=%s first_ruby=%s" % (
        mmr["thealex9817_rows_total"], mmr["thealex9817_rows_for_932"],
        mmr["first_ruby_condition_holds"]))
    for sec in ["erdosproblems", "erdosproblemaday_problem", "erdosproblemaday_report",
                "submission_5c96ef", "submission_3xqnac", "formal_conjectures_932",
                "oeis_b387863", "oeis_b387864", "oeis_pages", "reference_prior"]:
        print(sec.upper() + " " + json.dumps(out[sec], sort_keys=True))

if __name__ == "__main__":
    main()
