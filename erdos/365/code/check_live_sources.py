#!/usr/bin/env python3
"""Parse saved live sources for Erdos problem #365 and record the frontier.

Reads raw responses saved under --live-dir (default /tmp/opencode/365/live),
writes results/live_sources.json, and prints a short human-readable report.
All parsing is offline: the fetch commands are recorded in logs/commands.txt.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
from pathlib import Path

LIVE_FILES = {
    "mathmining.html": "https://mathmining.xyz",
    "erdosproblems.html": "https://www.erdosproblems.com/365",
    "epday.html": "https://erdosproblemaday.com/problem/365",
    "epday_report.html": "https://erdosproblemaday.com/report/365",
    "history365.html": "https://www.erdosproblems.com/history/365",
    "forum_proof_claims_365.html": "https://www.erdosproblems.com/forum/thread/365/proof-claims",
    "formal_conjectures_365.lean": "https://raw.githubusercontent.com/google-deepmind/formal-conjectures/main/FormalConjectures/ErdosProblems/365.lean",
    "primepuzzles_053.html": "https://www.primepuzzles.net/problems/prob_053.htm",
    "oeis_A060355.html": "https://oeis.org/A060355",
    "A060355_b.txt": "https://oeis.org/A060355/b060355.txt",
    "oeis_A060859.html": "https://oeis.org/A060859",
    "A060859_b.txt": "https://oeis.org/A060859/b060859.txt",
    "oeis_A175155.html": "https://oeis.org/A175155",
    "A175155_b.txt": "https://oeis.org/A175155/b175155.txt",
    "oeis_search_new_term1.json": "https://oeis.org/search?q=68272646647195749782087&fmt=json",
    "oeis_search_new_term2.json": "https://oeis.org/search?q=1394459165294282090654298769462387200&fmt=json",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def stripped_text(raw: str, joiner: str = " ") -> str:
    t = re.sub(r"<script.*?</script>", " ", raw, flags=re.S | re.I)
    t = re.sub(r"<style.*?</style>", " ", t, flags=re.S | re.I)
    t = re.sub(r"<wbr\s*/?>", "", t, flags=re.I)
    t = re.sub(r"<[^>]+>", joiner, t)
    t = html.unescape(t)
    if joiner == " ":
        return re.sub(r"[ \t\r\n]+", " ", t).strip()
    return t


def parse_b_file(path: Path):
    terms = []
    comments = []
    for line in path.read_text().splitlines():
        s = line.strip()
        if not s:
            continue
        if s.startswith("#"):
            comments.append(s)
            continue
        parts = s.split()
        if len(parts) >= 2 and parts[0].lstrip("-").isdigit():
            terms.append((int(parts[0]), int(parts[1])))
    return terms, comments


def parse_mathmining(raw: str) -> dict:
    m = re.search(r"const RAW=`(.*?)`", raw, flags=re.S)
    rows = [r.split("|") for r in m.group(1).split("\n") if r.strip()]
    m2 = re.search(r"const NOORIG=(\{.*?\});", raw, flags=re.S)
    noorig = json.loads(m2.group(1))
    all_rows = []
    for r in rows:
        if len(r) >= 6:
            all_rows.append({
                "slug": r[0], "problem": r[1], "date": r[2],
                "player": r[3], "claimed": r[4], "verdict": r[5],
                "in_noorig": r[0] in noorig,
                "noorig_reason": noorig.get(r[0]),
            })
    rows365 = [r for r in all_rows if r["problem"] == "365"]
    alex_rows = [r for r in all_rows if r["player"] == "thealex9817"]
    return {
        "raw_row_count": len(rows),
        "noorig_key_count": len(noorig),
        "rows_for_365": rows365,
        "problem_365_in_noorig": any(r["in_noorig"] for r in rows365) or any("365" in str(v) for v in noorig.values()),
        "any_noorig_value_mentions_365": [k for k, v in noorig.items() if "365" in str(v)],
        "thealex9817_rows_total": len(alex_rows),
        "thealex9817_rows_for_365": sum(1 for r in alex_rows if r["problem"] == "365"),
        "has_thealex9817_ruby_for_365": any(
            (r["claimed"] in ("SOLVED", "PARTIAL", "QUESTION") and r["verdict"] == "VERIFIED")
            or (r["verdict"] == "PARTIAL" and r["claimed"] != "EXPOSITION")
            for r in alex_rows if r["problem"] == "365"
        ),
        "counted_ruby_rows_for_365_any_player": [
            r for r in rows365
            if (not r["in_noorig"]) and (
                (r["verdict"] == "VERIFIED" and r["claimed"] != "EXPOSITION")
                or r["verdict"] == "PARTIAL"
            )
        ],
    }


def parse_erdosproblems(raw: str) -> dict:
    text = stripped_text(raw)
    links = sorted(set(re.findall(r'href="([^"]+)"', raw)))
    oeis = sorted(set(re.findall(r"https?://oeis\.org/(A\d{6})", raw)))
    last_edited = None
    m = re.search(r"last edited\s+(\d{1,2}\s+\w+\s+\d{4})", text, flags=re.I)
    if m:
        last_edited = m.group(1)
    return {
        "statement_present": "consecutive" in text.lower() and "powerful" in text.lower(),
        "first_question_present": "must either" in text.lower() and "square" in text.lower(),
        "counting_question_present": "log" in text.lower() and "bounded" in text.lower(),
        "oeis_links": oeis,
        "last_edited": last_edited,
        "golomb_12167_mention": "12167" in text,
        "walker_family_mention": "7^3" in text or "7^3x^2" in text or "7^3 x^2" in text,
    }


def parse_epday(raw: str) -> dict:
    text = stripped_text(raw)
    return {
        "status_open": "OPEN" in text,
        "database_updated": (re.search(r"database updated ([0-9-]+)", text).group(1)
                             if re.search(r"database updated ([0-9-]+)", text) else None),
        "mentions_report_partial": "S(10^{16})=26" in text or "S(10^16)=26" in text or "PARTIAL" in text,
        "aryan_hussain_sahir_attempt": "Aryan Hussain Sahir" in text,
        "attempt_claimed_partial": "claimed: PARTIAL" in text,
    }


def parse_epday_report(raw: str) -> dict:
    text = stripped_text(raw)
    return {
        "outcome_partial": "partial progress, not a solution" in text.lower() or "PARTIAL" in text,
        "s10_16_26": ("10^{16}" in text or "10^16" in text) and "26" in text,
        "five_non_square_pairs": "five pairs" in text.lower() or "five non-square" in text.lower(),
        "bound_29_100": "29/100" in text,
        "wave_date": "2026-07-28" if "2026-07-28" in text else None,
    }


def parse_prime_puzzles(raw: str) -> dict:
    # Remove <wbr> and tags while preserving digits; collapse whitespace.
    t = stripped_text(raw, joiner="")
    t = re.sub(r"\s+", " ", t)
    cvals = [int(x) for x in re.findall(r"c\[(\d+)\]\s*=\s*(\d+)", t) and
             [m[1] for m in re.findall(r"c\[(\d+)\]\s*=\s*(\d+)", t)]]
    dvals = [m[1] for m in re.findall(r"d\[(\d+)\]\s*=\s*(\d+)", t)]
    cnum = [int(x) for x in cvals]
    dnum = [int(x) for x in dvals]
    w_rows = []
    for i, (c, d) in enumerate(zip(cnum, dnum)):
        eq = (27 * d * d + 1 == 343 * c * c)
        w_rows.append({
            "index": i, "c": str(c), "d": str(d),
            "c_digits": len(str(c)), "d_digits": len(str(d)),
            "n": str(27 * d * d) if eq else None,
            "n_digits": len(str(27 * d * d)) if eq else None,
            "identity_27d2_plus_1_eq_343c2": eq,
        })
    # Vantieghem's 95-digit pair. Extract the x block between "x =" and "= 3^3".
    vant = None
    try:
        block = t.split("Vantieghem wrote")[1].split("Q2")[0]
        # x block: after "x =" up to "= 3^3"
        m = re.search(r"x\s*=\s*([0-9]+)\s*=\s*3\^3", block)
        if m:
            x = int(m.group(1))
            # check the printed factorizations too
            mfac = re.search(r"3\^3\s*\*\s*47\^2\s*\*\s*101\^2\s*\*\s*11280817\^2\s*\*\s*([0-9]+)\^2", block)
            mfac2 = re.search(r"x\+1\s*=\s*2\^2\s*\*\s*7\^2\s*\*\s*769\^4\s*\*\s*69997\^3\s*\*\s*([0-9]+)\^2", block)
            ok1 = ok2 = False
            if mfac:
                A = int(mfac.group(1))
                ok1 = (x == 3**3 * 47**2 * 101**2 * 11280817**2 * A**2)
            if mfac2:
                B = int(mfac2.group(1))
                ok2 = (x + 1 == 2**2 * 7**2 * 769**4 * 69997**3 * B**2)
            vant = {
                "x": str(x), "digits": len(str(x)),
                "x_factorization_checks": ok1,
                "x_plus_1_factorization_checks": ok2,
            }
    except Exception:
        vant = None
    w_max = max((int(r["n"]) for r in w_rows if r["n"]), default=0)
    v_x = int(vant["x"]) if vant else 0
    max_n = max(w_max, v_x)
    known = [int(r["n"]) for r in w_rows if r["n"]]
    if vant:
        known.append(v_x)
    return {
        "wroblewski_rows": w_rows,
        "wroblewski_max_n": str(w_max) if w_max else None,
        "vantieghem_pair": vant,
        "max_explicit_n_found": str(max_n) if max_n else None,
        "max_explicit_digits": len(str(max_n)) if max_n else None,
        "known_explicit_n_values": [str(v) for v in sorted(set(known))],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--live-dir", default="/tmp/opencode/365/live")
    ap.add_argument("--out", default="results/live_sources.json")
    args = ap.parse_args()
    live = Path(args.live_dir)

    files_info = {}
    raw = {}
    for name, url in LIVE_FILES.items():
        p = live / name
        if p.exists():
            raw[name] = p.read_text(errors="replace")
            files_info[name] = {
                "url": url, "present": True,
                "bytes": p.stat().st_size,
                "sha256": sha256_file(p),
            }
        else:
            files_info[name] = {"url": url, "present": False}

    out = {
        "checked_utc": "2026-12-25",
        "source_files": files_info,
        "mathmining": parse_mathmining(raw["mathmining.html"]),
        "erdosproblems": parse_erdosproblems(raw["erdosproblems.html"]),
        "epday": parse_epday(raw["epday.html"]),
        "epday_report": parse_epday_report(raw["epday_report.html"]),
        "prime_puzzles": parse_prime_puzzles(raw["primepuzzles_053.html"]),
    }

    b355, c355 = parse_b_file(live / "A060355_b.txt")
    b859, c859 = parse_b_file(live / "A060859_b.txt")
    b175, c175 = parse_b_file(live / "A175155_b.txt")
    out["oeis"] = {
        "A060355": {
            "b_file_terms": len(b355),
            "first_term": str(b355[0][1]),
            "last_term": str(b355[-1][1]),
            "last_index": b355[-1][0],
            "last_digits": len(str(b355[-1][1])),
            "comment_lines": c355,
            "url": "https://oeis.org/A060355",
        },
        "A060859": {
            "b_file_terms": len(b859),
            "first_term": str(b859[0][1]),
            "last_term": str(b859[-1][1]),
            "last_index": b859[-1][0],
            "last_digits": len(str(b859[-1][1])),
            "comment_lines": c859,
            "url": "https://oeis.org/A060859",
        },
        "A175155": {
            "b_file_numeric_lines": len(b175),
            "first_term": str(b175[0][1]),
            "last_term": str(b175[-1][1]),
            "last_index": b175[-1][0],
            "last_digits": len(str(b175[-1][1])),
            "comment_lines": c175[:4],
            "url": "https://oeis.org/A175155",
        },
    }
    searches = {}
    for key in ("oeis_search_new_term1.json", "oeis_search_new_term2.json"):
        txt = raw.get(key, "")
        searches[key] = {"raw": txt.strip(), "no_results_null": txt.strip() == "null"}
    out["oeis_searches"] = searches
    out["formal_conjectures"] = {
        "bytes": files_info.get("formal_conjectures_365.lean", {}).get("bytes"),
        "contains_erdos_365_namespace": "namespace Erdos365" in raw.get("formal_conjectures_365.lean", ""),
        "contains_golomb_pair": "golomb_pair" in raw.get("formal_conjectures_365.lean", ""),
    }
    out["forum"] = {
        "proof_claims_page_present": "forum_proof_claims_365.html" in raw,
        "says_no_proof_claims": "No proof claims have been submitted yet" in raw.get("forum_proof_claims_365.html", ""),
    }

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(out, indent=2) + "\n")

    mm = out["mathmining"]
    print(f"mathmining RAW rows: {mm['raw_row_count']}")
    print(f"mathmining NOORIG keys: {mm['noorig_key_count']}")
    print(f"365 rows on mathmining: {json.dumps(mm['rows_for_365'])}")
    print(f"365 in NOORIG keys/values: {mm['problem_365_in_noorig']}")
    print(f"thealex9817 rows total: {mm['thealex9817_rows_total']}")
    print(f"thealex9817 rows for 365: {mm['thealex9817_rows_for_365']}")
    print(f"has thealex9817 ruby for 365: {mm['has_thealex9817_ruby_for_365']}")
    print(f"counted ruby rows for 365 (any player): {len(mm['counted_ruby_rows_for_365_any_player'])}")
    print(f"erdosproblems keys: {json.dumps(out['erdosproblems'], sort_keys=True)}")
    print(f"epday keys: {json.dumps(out['epday'], sort_keys=True)}")
    print(f"epday report keys: {json.dumps(out['epday_report'], sort_keys=True)}")
    print(f"OEIS A060355 terms={len(b355)} last={b355[-1][1]} (digits={len(str(b355[-1][1]))})")
    print(f"OEIS A060859 terms={len(b859)} last={b859[-1][1]} (digits={len(str(b859[-1][1]))})")
    print(f"OEIS A175155 numeric lines={len(b175)} last={b175[-1][1]} (digits={len(str(b175[-1][1]))})")
    pp = out["prime_puzzles"]
    print(f"primepuzzles Wroblewski rows={len(pp['wroblewski_rows'])} max_n_digits={pp['max_explicit_digits']}")
    if pp.get("vantieghem_pair"):
        print(f"primepuzzles Vantieghem x digits={pp['vantieghem_pair']['digits']} factorization_checks="
              f"{pp['vantieghem_pair']['x_factorization_checks']}/"
              f"{pp['vantieghem_pair']['x_plus_1_factorization_checks']}")
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
