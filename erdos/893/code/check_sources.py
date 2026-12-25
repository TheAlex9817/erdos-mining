#!/usr/bin/env python3
"""Parse the saved live sources for Erdos problem #893 (OEIS A046801) and
record the frontier and the first-ruby condition.

Reads raw responses saved under --live-dir (default ../results/live relative
to this script), writes results/live_sources.json, and prints a short report.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
from pathlib import Path

URLS = {
    "mathmining.html": "https://mathmining.xyz",
    "erdosproblems.html": "https://www.erdosproblems.com/893",
    "erdos_history.html": "https://www.erdosproblems.com/history/893",
    "epday.html": "https://erdosproblemaday.com/problem/893",
    "epday_report.html": "https://erdosproblemaday.com/report/893",
    "oeis.html": "https://oeis.org/A046801",
    "oeis_b.txt": "https://oeis.org/A046801/b046801.txt",
    "oeis_A401468.html": "https://oeis.org/A401468",
    "oeis_A401468_b.txt": "https://oeis.org/A401468/b401468.txt",
    "formal_conjectures_893.lean": (
        "https://raw.githubusercontent.com/google-deepmind/formal-conjectures/"
        "main/FormalConjectures/ErdosProblems/893.lean"
    ),
}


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
    rows = [r.split("|") for r in m.group(1).split("\n") if r.strip()]
    m2 = re.search(r"const NOORIG=(\{.*?\});", raw, flags=re.S)
    noorig = json.loads(m2.group(1))
    rows893 = [
        {
            "slug": r[0],
            "problem": r[1],
            "date": r[2],
            "player": r[3],
            "claimed": r[4],
            "verdict": r[5],
            "in_noorig": r[0] in noorig,
            "noorig_reason": noorig.get(r[0]),
        }
        for r in rows
        if len(r) >= 6 and r[1] == "893"
    ]
    alex_rows = [r for r in rows if len(r) >= 4 and r[3] == "thealex9817"]
    alex_for_893 = [r for r in alex_rows if r[1] == "893"]
    return {
        "raw_row_count": len(rows),
        "noorig_key_count": len(noorig),
        "rows_for_893": rows893,
        "problem_893_in_noorig": "893" in noorig
        or any(r["in_noorig"] for r in rows893),
        "noorig_keys_or_values_mentioning_893": [
            [k, v] for k, v in noorig.items() if "893" in str(k) or "893" in str(v)
        ],
        "thealex9817_rows_total": len(alex_rows),
        "thealex9817_rows_for_893": len(alex_for_893),
        "has_thealex9817_ruby_for_893": len(alex_for_893) > 0,
        "first_ruby_condition_holds": (
            ("893" not in noorig)
            and not any(r["in_noorig"] for r in rows893)
            and len(alex_for_893) == 0
        ),
    }


def parse_erdosproblems(raw: str) -> dict:
    text = stripped_text(raw)
    links = sorted(set(re.findall(r'href="([^"]+)"', raw)))
    oeis_links = [u for u in links if "oeis.org" in u]
    return {
        "statement_present": (
            "f(n)=\\sum_{1\\leq k\\leq n}\\tau(2^k-1)" in text
            and "Does $f(2n)/f(n)$ tend to a limit?" in text
        ),
        "kovac_luca_mentioned": "Kova\\v{c} and Luca" in text or "Kovač and Luca" in text,
        "limsup_infinity_mentioned": "\\limsup" in text and "\\infty" in text,
        "formalised_statement": "Formalised statement? Yes" in text,
        "proof_claims_count_0": "Proof claims (0)" in text,
        "expositions_count_0": "Expositions (0)" in text,
        "oeis_links": oeis_links,
        "accessed_date": "2026-12-25" if "accessed 2026-12-25" in text else None,
    }


def parse_history(raw: str) -> dict:
    text = stripped_text(raw)
    dates = sorted(set(re.findall(r"\b\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\b", text)))
    return {
        "revision_dates": dates,
        "latest_revision_date": dates[-1] if dates else None,
    }


def parse_epday(raw: str) -> dict:
    text = stripped_text(raw)
    return {
        "title_present": "Erdős Problem #893: Divisor counts of Mersenne numbers" in text,
        "status_open": "OPEN" in text and "No proof or disproof is known" in text,
        "database_updated": "2025-08-31" if "database updated 2025-08-31" in text else None,
        "working_report_mentioned": "WORKING REPORT BY THIS SITE" in text,
        "report_url": "https://erdosproblemaday.com/report/893",
        "working_report_summary_mentions_bound": "f(2n)/f(n)>2" in text,
        "working_report_summary_mentions_cert_138": "certificate through n=138" in text,
        "only_site_working_report_attempt": "PARTIAL" in text,
    }


def parse_report(raw: str) -> dict:
    text = stripped_text(raw)
    return {
        "date_checked": "2026-07-28" if "Date checked: 2026-07-28 UTC" in text else None,
        "status_partial": "PARTIAL" in text,
        "uniform_bound_f2n_over_fn_gt_2": "f(2n)}{f(n)}>2" in text
        or "f(2n)}{f(n)}>2" in text.replace(" ", ""),
        "mentions_bang_zsigmondy": "Bang" in text and "Zsigmondy" in text,
        "exact_all_ratios_through_138": "all exact ratios through \\(n=138\\)" in text
        or "through \\(n=138\\)" in text,
        "exact_computation_to_n276": "through \\(n=276\\)" in text,
        "mentions_kovac_luca_db_assisted_through_603": (
            "through ratio index \\(603\\)" in text
        ),
        "explicitly_not_a_range_extension": "not a range extension" in text,
        "pari_version_used": "PARI/GP 2.15.4" if "PARI/GP 2.15.4" in text else None,
    }


def parse_b_file(path: Path) -> dict:
    lines = [ln.strip() for ln in path.read_text().splitlines() if ln.strip()]
    pairs = []
    for ln in lines:
        a, b = ln.split()
        pairs.append((int(a), int(b)))
    contiguous = [n for n, _ in pairs] == list(range(1, len(pairs) + 1))
    return {
        "term_count": len(pairs),
        "first": pairs[0],
        "last": pairs[-1],
        "contiguous_from_1": contiguous,
    }


def parse_oeis_a046801(raw: str, bfile: Path) -> dict:
    text = stripped_text(raw)
    return {
        "name_present": "Number of divisors of 2^n-1." in text,
        "offset_present": "OFFSET 1,2" in text,
        "links_table_1_1212": "Table of n, a(n) for n = 1..1212" in text,
        "links_mentions_erdos_893": "Problem 893" in text,
        "links_mentions_A401468": "A401468" in text,
        "last_modified": (
            "December 25 15:57 EST 2026"
            if "Last modified December 25 15:57 EST 2026" in text
            else None
        ),
        "b_file": parse_b_file(bfile),
    }


def parse_oeis_a401468(raw: str, bfile: Path) -> dict:
    text = stripped_text(raw)
    return {
        "name_present": "a(n) = Sum_{k=1..n} A046801" in text,
        "comment_present": "This is f(n) in Erdős Problem 893." in text,
        "offset_present": "OFFSET 1,2" in text,
        "b_file": parse_b_file(bfile),
    }


def parse_lean(raw: str) -> dict:
    return {
        "defines_f_sum_sigma0": "def f (n : ℕ) : ℕ :=" in raw and "σ 0 (2^k - 1)" in raw,
        "main_open_question": "@[category research open" in raw
        and "Tendsto (fun n : ℕ => (f (2 * n) : ℝ) / (f n : ℝ)) atTop atTop" in raw,
        "unbounded_variant": "theorem erdos_893.variants.unbounded" in raw,
    }


def main() -> None:
    here = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser()
    ap.add_argument("--live-dir", default=str(here.parent / "results" / "live"))
    ap.add_argument(
        "--out",
        default=str(here.parent / "results" / "live_sources.json"),
    )
    args = ap.parse_args()
    live = Path(args.live_dir)
    out_path = Path(args.out)

    files = {}
    for name, url in URLS.items():
        p = live / name
        files[name] = {
            "url": url,
            "present": p.exists(),
            "bytes": p.stat().st_size if p.exists() else 0,
            "sha256": sha256_file(p) if p.exists() else None,
        }

    result = {
        "checked_utc": "2026-12-25",
        "source_files": files,
        "mathmining": parse_mathmining((live / "mathmining.html").read_text()),
        "erdosproblems": parse_erdosproblems((live / "erdosproblems.html").read_text()),
        "erdosproblems_history": parse_history((live / "erdos_history.html").read_text()),
        "erdosproblemaday": parse_epday((live / "epday.html").read_text()),
        "erdosproblemaday_report": parse_report((live / "epday_report.html").read_text()),
        "oeis_A046801": parse_oeis_a046801(
            (live / "oeis.html").read_text(), live / "oeis_b.txt"
        ),
        "oeis_A401468": parse_oeis_a401468(
            (live / "oeis_A401468.html").read_text(), live / "oeis_A401468_b.txt"
        ),
        "formal_conjectures_lean": parse_lean(
            (live / "formal_conjectures_893.lean").read_text()
        ),
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")

    mm = result["mathmining"]
    print("checked_utc:", result["checked_utc"])
    print("mathmining RAW rows:", mm["raw_row_count"])
    print("mathmining NOORIG keys:", mm["noorig_key_count"])
    print("893 rows on mathmining:", mm["rows_for_893"])
    print("893 in NOORIG:", mm["problem_893_in_noorig"])
    print("thealex9817 rows total:", mm["thealex9817_rows_total"])
    print("thealex9817 rows for 893:", mm["thealex9817_rows_for_893"])
    print("has_thealex9817_ruby_for_893:", mm["has_thealex9817_ruby_for_893"])
    print("first_ruby_condition_holds:", mm["first_ruby_condition_holds"])
    print("erdosproblems:", result["erdosproblems"])
    print("erdosproblems_history:", result["erdosproblems_history"])
    print("erdosproblemaday:", result["erdosproblemaday"])
    print("erdosproblemaday_report:", result["erdosproblemaday_report"])
    print("oeis_A046801:", result["oeis_A046801"])
    print("oeis_A401468:", result["oeis_A401468"])
    print("lean:", result["formal_conjectures_lean"])
    print("wrote", out_path)


if __name__ == "__main__":
    main()
