#!/usr/bin/env python3
"""Parse the saved 2026-12-25 live snapshots into results/live_sources.json."""
import hashlib
import html
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LIVE = os.path.join(ROOT, "results", "live")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def page_text(fn):
    with open(os.path.join(LIVE, fn), encoding="utf-8", errors="replace") as f:
        s = f.read()
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", s, flags=re.S | re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    t = html.unescape(t)
    t = re.sub(r"\s+", " ", t)
    return t.strip()


def main():
    out = {"snapshot_date": "2026-12-25", "files": {}}

    all_files = sorted(os.listdir(LIVE))
    for fn in all_files:
        out["files"][fn] = {
            "path": f"results/live/{fn}",
            "bytes": os.path.getsize(os.path.join(LIVE, fn)),
            "sha256": sha256_file(os.path.join(LIVE, fn)),
        }

    # --- MathMining ---
    mm_fn = "mathmining_2026-12-25.html"
    with open(os.path.join(LIVE, mm_fn), encoding="utf-8", errors="replace") as f:
        mm = f.read()
    mraw = re.search(r"const RAW\s*=\s*`([^`]*)`", mm)
    mnoorig = re.search(r"const NOORIG\s*=\s*(\{.*?\})\s*;", mm, re.S)
    if not mraw or not mnoorig:
        raise RuntimeError("failed to parse MathMining RAW/NOORIG")
    raw_lines = [l for l in mraw.group(1).splitlines() if l.strip()]
    raw_rows = [l.split("|") for l in raw_lines]
    noorig = json.loads(mnoorig.group(1))
    rows695 = [r for r in raw_rows if len(r) >= 6 and r[1] == "695"]
    thealex_rows = [r for r in raw_rows if len(r) >= 6 and r[3] == "thealex9817"]
    rows695_json = [
        {
            "slug": r[0], "problem": int(r[1]), "date": r[2], "player": r[3],
            "claim": r[4], "verdict": r[5], "in_NOORIG": r[0] in noorig,
            "NOORIG_reason": noorig.get(r[0]),
        }
        for r in rows695
    ]
    out["mathmining"] = {
        "url": "https://mathmining.xyz/",
        "raw_rows": len(raw_rows),
        "noorig_keys": len(noorig),
        "rows_for_695": rows695_json,
        "problem_695_not_Noorig": all(not x["in_NOORIG"] for x in rows695_json) if rows695_json else None,
        "thealex9817_total_rows": len(thealex_rows),
        "thealex9817_rows_for_695": [r for r in thealex_rows if r[1] == "695"],
        "has_thealex9817_ruby_for_695": any(r[1] == "695" for r in thealex_rows),
        "thealex9817_counted_ruby_total_non_NOORIG": sum(
            1 for r in thealex_rows if r[5] in ("VERIFIED", "PARTIAL") and r[0] not in noorig
        ),
    }

    # --- erdosproblems.com/695 ---
    ep_fn = "erdosproblems_695_2026-12-25.html"
    ep = page_text(ep_fn)
    out["erdosproblems_695"] = {
        "url": "https://www.erdosproblems.com/695",
        "contains_prime_chain_phrase": "prime chain" in ep,
        "contains_lim_question": "lim" in ep and "p_k" in ep,
        "contains_exp_question": "exp(k" in ep or "exp(k(log k)" in ep,
        "contains_Linnik": "Linnik" in ep,
        "contains_Ford_Konyagin_Luca": "Ford, Konyagin, and Luca" in ep,
        "contains_last_edited_17_Oct_2025": "17 October 2025" in ep,
        "contains_A061092": "A061092" in ep,
    }

    # --- erdosproblemaday.com/problem/695 ---
    ed_fn = "erdosproblemaday_695_2026-12-25.html"
    ed = page_text(ed_fn)
    attempts = []
    for m in re.finditer(
        r"#695\s*·\s*(\d{4}-\d{2}-\d{2})\s*·\s*(.*?)\s*·\s*claimed:\s*(\w+)",
        ed,
    ):
        attempts.append({"date": m.group(1), "who_or_text": m.group(2), "claim": m.group(3)})
    out["erdosproblemaday_695"] = {
        "url": "https://erdosproblemaday.com/problem/695",
        "status_OPEN": "OPEN" in ed,
        "database_updated_2025_08_31": "2025-08-31" in ed,
        "contains_working_report_link": "/report/695" in ed,
        "contains_OEIS_A061092": "A061092" in ed,
        "attempts": attempts,
        "attempt_players_present": {
            "Nicolas Fernando Martini": "Nicolas Fernando Martini" in ed,
            "backlands420": "backlands420" in ed,
            "David Balsa": "David Balsa" in ed,
        },
        "submission_slugs_present": {
            "qpz92x": "qpz92x" in open(os.path.join(LIVE, ed_fn), encoding="utf-8", errors="replace").read(),
            "rgj598": "rgj598" in open(os.path.join(LIVE, ed_fn), encoding="utf-8", errors="replace").read(),
            "waifuq": "waifuq" in open(os.path.join(LIVE, ed_fn), encoding="utf-8", errors="replace").read(),
        },
    }

    # --- submissions and report text checks ---
    def check_text(fn, needles):
        t = page_text(fn)
        return {n: (n in t) for n in needles}

    out["submissions"] = {
        "qpz92x": {
            "url": "https://erdosproblemaday.com/submission/qpz92x",
            "checks": check_text(
                "erdosproblemaday_submission_qpz92x_2026-12-25.html",
                ["VERIFIED", "2026-12-25", "866,284,735,109,723", "M_22", "only prime up to that size"],
            ),
        },
        "rgj598": {
            "url": "https://erdosproblemaday.com/submission/rgj598",
            "checks": check_text(
                "erdosproblemaday_submission_rgj598_2026-12-25.html",
                [
                    "VERIFIED", "M_15 to M_21", "377982107", "1432349099",
                    "22111003847", "54560052479", "619108107719",
                    "7242080052479", "64750853277599",
                ],
            ),
        },
        "waifuq": {
            "url": "https://erdosproblemaday.com/submission/waifuq",
            "checks": check_text(
                "erdosproblemaday_submission_waifuq_2026-12-25.html",
                [
                    "VERIFIED", "lengths 13, 14 and 21 to 25",
                    "11407852252734739", "102340420623911299",
                    "693027787614237463",
                ],
            ),
        },
        "report_695": {
            "url": "https://erdosproblemaday.com/report/695",
            "checks": check_text(
                "erdosproblemaday_report_695_2026-12-25.html",
                ["2,230,095", "36,449,279", "M_h", "14", "2026-07-28"],
            ),
        },
    }

    # --- OEIS A061092 ---
    a61_html = page_text("oeis_A061092_2026-12-25.html")
    b61_fn = "oeis_A061092_b061092_2026-12-25.txt"
    b61_rows = []
    with open(os.path.join(LIVE, b61_fn), encoding="utf-8") as f:
        for line in f:
            parts = line.split()
            if len(parts) == 2 and parts[0].isdigit():
                b61_rows.append((int(parts[0]), int(parts[1])))
    b61_rows.sort()
    out["oeis_A061092"] = {
        "url": "https://oeis.org/A061092",
        "b_file_url": "https://oeis.org/A061092/b061092.txt",
        "definition_present": "a(0) = 1; for n>0, a(n) = smallest prime of the form k*a(n-1) + 1" in a61_html,
        "offset_0_2_present": "OFFSET 0,2" in a61_html or "0,2" in a61_html,
        "b_file_rows": len(b61_rows),
        "b_file_first": list(b61_rows[0]) if b61_rows else None,
        "b_file_last": list(b61_rows[-1]) if b61_rows else None,
        "b_file_last_10": [list(x) for x in b61_rows[-10:]],
        "b_file_sha256": sha256_file(os.path.join(LIVE, b61_fn)),
    }

    # --- OEIS A082449 ---
    a82_html = page_text("oeis_A082449_2026-12-25.html")
    b82_fn = "oeis_A082449_b082449_2026-12-25.txt"
    b82_rows = []
    with open(os.path.join(LIVE, b82_fn), encoding="utf-8") as f:
        for line in f:
            parts = line.split()
            if len(parts) == 2 and parts[0].isdigit():
                b82_rows.append((int(parts[0]), int(parts[1])))
    b82_rows.sort()
    mcomment = re.search(r"a\(18\), a\(19\), \.\.\., a\(27\) <= (.*?) respectively", a82_html)
    out["oeis_A082449"] = {
        "url": "https://oeis.org/A082449",
        "b_file_url": "https://oeis.org/A082449/b082449.txt",
        "definition_present": "Let f(p) = greatest prime divisor of p-1" in a82_html,
        "b_file_rows": len(b82_rows),
        "b_file_first": list(b82_rows[0]) if b82_rows else None,
        "b_file_last": list(b82_rows[-1]) if b82_rows else None,
        "b_file_values": {str(i): v for i, v in b82_rows},
        "b_file_sha256": sha256_file(os.path.join(LIVE, b82_fn)),
        "comment_bounds_line": mcomment.group(0) if mcomment else None,
        "contains_1973_terms_statement": "a(18), a(19), ..., a(27)" in a82_html,
        "contains_conjecture": "Conjecture: a(n) is the smallest prime p" in a82_html,
    }

    with open(os.path.join(ROOT, "results", "live_sources.json"), "w") as f:
        json.dump(out, f, indent=2, sort_keys=True)
        f.write("\n")
    print(json.dumps({
        "mathmining": {
            "raw_rows": out["mathmining"]["raw_rows"],
            "noorig_keys": out["mathmining"]["noorig_keys"],
            "rows_695": out["mathmining"]["rows_for_695"],
            "not_Noorig": out["mathmining"]["problem_695_not_Noorig"],
            "thealex9817_rows_695": out["mathmining"]["thealex9817_rows_for_695"],
            "thealex9817_total_rows": out["mathmining"]["thealex9817_total_rows"],
        },
        "oeis_A061092": {k: out["oeis_A061092"][k] for k in ["definition_present", "b_file_rows", "b_file_first", "b_file_last"]},
        "oeis_A082449": {k: out["oeis_A082449"][k] for k in ["definition_present", "b_file_rows", "b_file_last", "comment_bounds_line"]},
        "erdosproblemaday_attempts": out["erdosproblemaday_695"]["attempts"],
    }, indent=2))
    print("LIVE SOURCE PARSE DONE")


if __name__ == "__main__":
    main()
