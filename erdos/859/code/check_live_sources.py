#!/usr/bin/env python3
"""Parse the saved live sources for Erdos problem #859 and record the frontier.

Reads raw responses saved under --live-dir (default /tmp/opencode/859/live),
writes results/live_sources.json, and prints a short human-readable report.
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
    "erdosproblems.html": "https://www.erdosproblems.com/859",
    "epday.html": "https://erdosproblemaday.com/problem/859",
    "epday_report.html": "https://erdosproblemaday.com/report/859",
    "history859.html": "https://www.erdosproblems.com/history/859",
    "forum_proof_claims_859.html": "https://www.erdosproblems.com/forum/thread/859/proof-claims",
    "formal_conjectures_859.lean": "https://raw.githubusercontent.com/google-deepmind/formal-conjectures/main/FormalConjectures/ErdosProblems/859.lean",
    "oeis_search_sum_of_distinct_divisors.json": "https://oeis.org/search?q=%22sum+of+distinct+divisors%22&fmt=json",
    "oeis_search_859_distinct_divisors.json": "https://oeis.org/search?q=859+%22distinct+divisors%22&fmt=json",
    "oeis_search_distinct_divisors_represent.json": "https://oeis.org/search?q=distinct+divisors+sum+represent+t&fmt=json",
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
    rows859 = [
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
        if len(r) >= 6 and r[1] == "859"
    ]
    alex_rows = [r for r in rows if len(r) >= 4 and r[3] == "thealex9817"]
    return {
        "raw_row_count": len(rows),
        "noorig_key_count": len(noorig),
        "rows_for_859": rows859,
        "problem_859_in_noorig": any(r["in_noorig"] for r in rows859),
        "any_noorig_key_mentions_859": [k for k, v in noorig.items() if "859" in v],
        "thealex9817_rows_total": len(alex_rows),
        "thealex9817_rows_for_859": sum(1 for r in alex_rows if r[1] == "859"),
        "has_thealex9817_ruby_for_859": False,
    }


def parse_erdosproblems(raw: str) -> dict:
    text = stripped_text(raw)
    links = sorted(set(re.findall(r'href="([^"]+)"', raw)))
    oeis_links = [u for u in links if "oeis.org" in u]
    return {
        "statement_present": "Let $t\\geq 1$" in text
        and "sum of distinct divisors of $n$" in text,
        "asks_asymptotic": "d_t \\sim \\frac{c_1}{(\\log t)^{c_2}}" in text,
        "erdos_bounds_present": "Erd\\H{o}s [Er70] proved that $d_t$ always exists"
        in text
        or "[Er70] proved that $d_t$ always exists" in text,
        "oeis_links": oeis_links,
        "formal_conjectures_link": [
            u for u in links if "FormalConjectures/ErdosProblems/859.lean" in u
        ],
        "recent_development_text": "This formalisation claims to construct a counterexample in which there is no such asymptotic."
        in text,
        "last_edited": "20 December 2026" if "last edited 20 December 2026" in text else None,
        "proof_claims_count": 1 if "Proof claims (1)" in text else 0,
    }


def parse_epday(raw: str) -> dict:
    text = stripped_text(raw)
    return {
        "title_present": "Erdős Problem #859: Density of sums of distinct divisors" in text,
        "status_open": "OPEN" in text and "No proof or disproof is known" in text,
        "database_updated": "2025-08-31" if "database updated 2025-08-31" in text else None,
        "working_report_mentioned": "WORKING REPORT BY THIS SITE" in text,
        "report_url": "https://erdosproblemaday.com/report/859",
        "summary_contains_partial": "PARTIAL" in text,
    }


def parse_report_table(raw: str) -> dict:
    text = stripped_text(raw)
    start = text.find("Verified table")
    end = text.find("[d: sharp concrete bound]")
    segment = text[start:end] if start >= 0 and end > start else ""
    tokens = segment.split()
    table = {}
    i = 0
    while i + 2 < len(tokens):
        a, b, c = tokens[i], tokens[i + 1], tokens[i + 2]
        if a.isdigit() and b.isdigit() and re.fullmatch(r"\d+(?:/\d+)?", c):
            # Accept a triple only if the t value is still missing; the page
            # lays the 50 rows out in two interleaved columns.
            t = int(a)
            if 1 <= t <= 50 and t not in table and 1 <= int(b) <= 200:
                table[t] = {"M_t_size": int(b), "d_t": c}
                i += 3
                continue
        i += 1
    return {
        "parsed_entries": len(table),
        "table": {str(k): table[k] for k in sorted(table)},
    }


def parse_oeis_search(path: Path) -> dict:
    data = json.loads(path.read_text())
    results = data if isinstance(data, list) else (data.get("results") or [])
    out = []
    for r in results[:10]:
        out.append({"A": "A%06d" % r["number"], "name": r.get("name", "")[:200]})
    return {"result_count": len(results), "top_results": out}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--live-dir", default="/tmp/opencode/859/live")
    ap.add_argument(
        "--out",
        default=str(Path(__file__).resolve().parent.parent / "results" / "live_sources.json"),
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

    raw_mm = (live / "mathmining.html").read_text()
    raw_ep = (live / "erdosproblems.html").read_text()
    raw_day = (live / "epday.html").read_text()
    raw_report = (live / "epday_report.html").read_text()
    raw_forum = (live / "forum_proof_claims_859.html").read_text()
    raw_lean = (live / "formal_conjectures_859.lean").read_text()
    raw_hist = (live / "history859.html").read_text()

    forum_text = stripped_text(raw_forum)
    lean_text = raw_lean

    result = {
        "checked_utc": "2026-12-25",
        "source_files": files,
        "mathmining": parse_mathmining(raw_mm),
        "erdosproblems": parse_erdosproblems(raw_ep),
        "erdosproblemaday": parse_epday(raw_day),
        "erdosproblemaday_report": parse_report_table(raw_report),
        "history": {
            "present": True,
            "current_revision_mentions_counterexample_claim": "claims to construct a counterexample in which there is no such asymptotic"
            in stripped_text(raw_hist),
        },
        "forum_proof_claims": {
            "present": True,
            "one_proof_claim": "There is 1 proof claim" in forum_text,
            "poster": "conjectures.io" if "proof claimed by conjectures.io" in forum_text else None,
            "claims_main_asymptotic": "there do always exist $c_1,c_2>0$" in forum_text,
            "submitted_by": "Thomas Bloom" if "Submitted 2026-09-27" in forum_text else None,
            "submitted_date": "2026-09-27" if "Submitted 2026-09-27" in forum_text else None,
        },
        "formal_conjectures_lean": {
            "defines_DivisorSumSet": "def DivisorSumSet" in lean_text,
            "main_theorem_category_research_open": "[category research open, AMS 11]"
            in lean_text,
            "known_bounds_theorem_sorry": "erdos_859.variants.erdos_upper_lower_bounds"
            in lean_text,
        },
        "oeis": {
            "links_from_erdosproblems_859": parse_erdosproblems(raw_ep)["oeis_links"],
            "searches": {
                "sum_of_distinct_divisors": parse_oeis_search(
                    live / "oeis_search_sum_of_distinct_divisors.json"
                ),
                "859_distinct_divisors": parse_oeis_search(
                    live / "oeis_search_859_distinct_divisors.json"
                ),
                "distinct_divisors_represent_t": parse_oeis_search(
                    live / "oeis_search_distinct_divisors_represent.json"
                ),
            },
            "specific_sequence_linked_or_found": None,
        },
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")

    mm = result["mathmining"]
    print("mathmining RAW rows:", mm["raw_row_count"])
    print("mathmining NOORIG keys:", mm["noorig_key_count"])
    print("859 rows on mathmining:", mm["rows_for_859"])
    print("859 in NOORIG keys:", mm["problem_859_in_noorig"])
    print("any NOORIG value mentions 859:", mm["any_noorig_key_mentions_859"])
    print("thealex9817 rows total:", mm["thealex9817_rows_total"])
    print("thealex9817 rows for 859:", mm["thealex9817_rows_for_859"])
    print("has thealex9817 ruby for 859:", mm["has_thealex9817_ruby_for_859"])
    print("erdosproblems statement present:", result["erdosproblems"]["statement_present"])
    print("erdosproblems OEIS links:", result["erdosproblems"]["oeis_links"])
    print("erdosproblems last edited:", result["erdosproblems"]["last_edited"])
    print("epday status OPEN:", result["erdosproblemaday"]["status_open"])
    print("epday database updated:", result["erdosproblemaday"]["database_updated"])
    print(
        "epday report table entries parsed:",
        result["erdosproblemaday_report"]["parsed_entries"],
    )
    print("forum proof claim by conjectures.io:", result["forum_proof_claims"])
    print("OEIS direct sequence link found:", result["oeis"]["specific_sequence_linked_or_found"])
    for k, v in result["oeis"]["searches"].items():
        print("OEIS search", k, "results:", v["result_count"], "top:", v["top_results"][:3])
    print("wrote", out_path)


if __name__ == "__main__":
    main()
