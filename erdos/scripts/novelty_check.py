#!/usr/bin/env python3
"""novelty_check.py - read-only novelty check for an Erdos problem.

Local sources (always checked):
  survey/pages/<N>.txt   cached problem page
  survey/fc/             formal-conjectures checkout (Lean statement files)
  problems.yaml          local problem database entry
  <N>/                   local working directory (submission slugs)
  submissions.jsonl      submission manifest

Optional network sources (only when asked):
  --online               https://erdosproblemaday.com/submissions
  --oeis QUERY           https://oeis.org/search?q=QUERY&fmt=json

Network responses are cached under survey/webcache/ (or --cache-dir).
The tool writes nowhere else and never invents data: an unavailable
source is reported as unavailable.

Exit codes:
  0  references found
  1  no references found
  2  a requested source was unavailable (network error, HTTP error, or
     an unresolvable Erdos root); the local summary is still printed
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import html
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

USER_AGENT = "Mozilla/5.0 (X11; Linux x86_64) novelty_check/1.0"
MAX_TEXT_BYTES = 2 * 1024 * 1024
URL_SLUG_RE = re.compile(r"/submission/([a-z0-9]{5,12})\b", re.IGNORECASE)
BARE_SLUG_RE = re.compile(r"\bsubmission\s+([a-z0-9]{5,7})\b", re.IGNORECASE)
SKIP_DIRS = {"__pycache__", ".git", ".lake", "build", "node_modules", ".github"}


def default_root() -> Path:
    return Path(__file__).resolve().parent.parent


def read_text(path: Path, limit: int = MAX_TEXT_BYTES):
    """Read a text file (bounded); return None for missing/binary/unreadable files."""
    try:
        if not path.is_file():
            return None
        with path.open("rb") as fh:
            data = fh.read(limit + 1)
        if b"\0" in data[:4096]:
            return None
        return data[:limit].decode("utf-8", "replace")
    except OSError:
        return None


def today_utc() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")


def check_page(root: Path, n: int):
    rel = Path("survey") / "pages" / f"{n}.txt"
    text = read_text(root / rel)
    if text is None:
        return {"source": "page", "path": str(rel), "found": False}
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    title = next((ln for ln in lines if re.match(rf"^{n}\s*\|", ln)), None)
    m = re.search(r"last edited (\d{1,2} \w+ \d{4})", text)
    last_edited = m.group(1) if m else None
    oeis = None
    for i, ln in enumerate(lines):
        if ln.lower() == "oeis":
            for nxt in lines[i + 1:i + 3]:
                if nxt.lower() in {"yes", "no", "possible"}:
                    oeis = nxt.lower()
                    break
            break
    claims = []
    for ln in lines:
        if re.search(r"claims? (a |an )?(proof|result)", ln, re.IGNORECASE):
            claims.append(ln[:300])
    return {
        "source": "page",
        "path": str(rel),
        "found": True,
        "title": title,
        "last_edited": last_edited,
        "oeis": oeis,
        "claims": claims[:5],
        "lines": len(lines),
    }


def _clean(raw):
    return raw.strip().strip('"') if raw else raw


def _list_value(raw: str):
    return re.findall(r"\"([^\"]+)\"", raw or "")


def parse_problem_entry(path: Path, n: int):
    text = read_text(path)
    if text is None:
        return None
    lines = text.splitlines()
    start = None
    for i, line in enumerate(lines):
        m = re.match(r'- number:\s*"?(\d+)"?\s*$', line)
        if m and m.group(1) == str(n):
            start = i
            break
    if start is None:
        return None
    end = len(lines)
    for j in range(start + 1, len(lines)):
        if re.match(r"- number:", lines[j]):
            end = j
            break
    block = lines[start:end]
    entry = {}
    section = None
    for line in block:
        m = re.match(r"^  ([A-Za-z_]+):\s*(.*)$", line)
        if m:
            section = m.group(1)
            value = m.group(2).strip()
            if value:
                entry.setdefault(section, value)
            continue
        m = re.match(r"^    ([A-Za-z_]+):\s*(.*)$", line)
        if m and section:
            entry[f"{section}.{m.group(1)}"] = m.group(2).strip()
    result = {
        "source": "problem-db",
        "path": str(path),
        "found": True,
        "status": _clean(entry.get("status.state")),
        "status_last_update": _clean(entry.get("status.last_update")),
        "informal_status": _clean(entry.get("informal_status.state")),
        "formal_status": _clean(entry.get("formal_status.state")),
        "oeis": _list_value(entry.get("oeis", "")),
        "tags": _list_value(entry.get("tags", "")),
        "forum_posts": _clean(entry.get("forum.posts")),
    }
    section = None
    for line in block:
        m = re.match(r"^  ([A-Za-z_]+):\s*$", line)
        if m:
            section = m.group(1)
            continue
        m = re.match(r"^    - (.+)$", line)
        if m and section in ("oeis", "tags"):
            result[section].append(m.group(1).strip().strip('"'))
    return result


def fc_commit(fc_dir: Path):
    try:
        out = subprocess.run(
            ["git", "-C", str(fc_dir), "rev-parse", "--short", "HEAD"],
            capture_output=True, text=True, timeout=5,
        )
        return out.stdout.strip() or None
    except (OSError, subprocess.SubprocessError):
        return None


def check_fc(root: Path, n: int):
    fc_dir = root / "survey" / "fc"
    rel_dir = "survey/fc"
    if not fc_dir.is_dir():
        return {"source": "formal-conjectures", "path": rel_dir, "found": False, "matches": []}
    target = f"{n}.lean"
    theorem_re = re.compile(rf"\berdos_{n}\b")
    matches = []
    for dirpath, dirnames, filenames in os.walk(fc_dir):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            if not fn.endswith(".lean"):
                continue
            p = Path(dirpath) / fn
            reasons = []
            if fn == target:
                reasons.append("file name")
            text = read_text(p, 1024 * 1024)
            if text and theorem_re.search(text):
                reasons.append(f"theorem erdos_{n}")
            if reasons:
                matches.append({"path": str(p.relative_to(root)), "reasons": reasons})
    return {
        "source": "formal-conjectures",
        "path": rel_dir,
        "found": bool(matches),
        "commit": fc_commit(fc_dir),
        "matches": matches,
    }


def check_local_dir(root: Path, n: int):
    d = root / str(n)
    rel = str(n)
    if not d.is_dir():
        return {"source": "local-dir", "path": rel, "found": False, "slugs": {}}
    slugs = {}
    for dirpath, dirnames, filenames in os.walk(d):
        dirnames[:] = [x for x in dirnames if x not in SKIP_DIRS]
        for fn in filenames:
            p = Path(dirpath) / fn
            if p.suffix in {".pyc", ".pyo", ".o", ".so", ".a", ".png", ".jpg", ".jpeg", ".pdf", ".gz", ".zip"}:
                continue
            text = read_text(p)
            if not text:
                continue
            hits = list(URL_SLUG_RE.finditer(text)) + list(BARE_SLUG_RE.finditer(text))
            for m in hits:
                slug = m.group(1).lower()
                line = text.count("\n", 0, m.start()) + 1
                slugs.setdefault(slug, []).append(f"{p.relative_to(root)}:{line}")
    return {"source": "local-dir", "path": rel, "found": bool(slugs), "slugs": slugs}


def check_manifest(root: Path, n: int):
    rel = Path("submissions.jsonl")
    text = read_text(root / rel)
    entries = []
    if text:
        for i, line in enumerate(text.splitlines(), 1):
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                entries.append({"line": i, "error": "invalid JSON"})
                continue
            if str(obj.get("problem")) == str(n):
                obj["_line"] = i
                entries.append(obj)
    return {"source": "submissions.jsonl", "path": str(rel),
            "found": bool(entries), "entries": entries}


def fetch(url: str, cache_path: Path, refresh: bool):
    """Return (bytes|None, status). Caches only successful responses."""
    if cache_path.is_file() and not refresh:
        return cache_path.read_bytes(), "cached"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = resp.read()
            status = getattr(resp, "status", 200)
    except urllib.error.HTTPError as exc:
        return None, f"HTTP {exc.code}"
    except Exception as exc:  # noqa: BLE001 - report, never invent data
        return None, f"network error: {type(exc).__name__}: {exc}"
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_bytes(data)
    return data, f"HTTP {status}"


def check_online(root: Path, cache_dir: Path, n: int, refresh: bool):
    url = "https://erdosproblemaday.com/submissions"
    cache_path = cache_dir / f"erdosproblemaday_submissions_{today_utc()}.html"
    data, status = fetch(url, cache_path, refresh)
    if data is None:
        return {"source": "online", "url": url, "ok": False, "status": status,
                "found": False, "hits": [], "slugs": []}
    text = data.decode("utf-8", "replace")
    plain = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text)))
    hits, slugs = [], set()
    for m in re.finditer(rf"#\s*{n}\b", plain):
        frag = plain[max(0, m.start() - 120):m.end() + 200].strip()
        hits.append(frag)
        slugs.update(URL_SLUG_RE.findall(frag))
        if len(hits) >= 5:
            break
    return {"source": "online", "url": url, "ok": True, "status": status,
            "found": bool(hits), "hits": hits, "slugs": sorted(slugs),
            "cache": str(cache_path)}


def check_oeis(cache_dir: Path, query: str, refresh: bool):
    url = "https://oeis.org/search?q=" + urllib.parse.quote(query) + "&fmt=json"
    key = hashlib.sha1(query.encode("utf-8")).hexdigest()[:12]
    cache_path = cache_dir / f"oeis_{key}_{today_utc()}.json"
    data, status = fetch(url, cache_path, refresh)
    if data is None:
        return {"source": "oeis", "url": url, "ok": False, "status": status, "found": False}
    try:
        payload = json.loads(data)
    except json.JSONDecodeError:
        return {"source": "oeis", "url": url, "ok": False, "status": "invalid JSON", "found": False}
    if isinstance(payload, list):
        results, count = payload, len(payload)
    else:
        results = payload.get("results") if isinstance(payload, dict) else None
        if results is None and isinstance(payload, dict) and payload.get("number"):
            results = [payload]
        results = results or []
        count = payload.get("count") if isinstance(payload, dict) else None
    hits = []
    for item in results[:5]:
        number = item.get("number")
        hits.append({
            "number": f"A{number:06d}" if isinstance(number, int) else number,
            "name": (item.get("name") or "")[:200],
            "data": (item.get("data") or "")[:120],
        })
    return {"source": "oeis", "url": url, "ok": True, "status": status,
            "found": bool(hits), "count": count,
            "hits": hits, "cache": str(cache_path)}


def render(report) -> str:
    n = report["problem"]
    out = [f"=== novelty check: Erdos #{n} ===",
           f"root: {report['root']}   mode: {report['mode']}", ""]
    page = report["page"]
    if page["found"]:
        out.append(f"[page] {page['path']}: found ({page['lines']} non-empty lines)")
        if page.get("title"):
            out.append(f"  title: {page['title']}")
        if page.get("last_edited"):
            out.append(f"  last edited: {page['last_edited']}")
        if page.get("oeis"):
            out.append(f"  OEIS: {page['oeis']}")
        for claim in page.get("claims", []):
            out.append(f"  claim note: {claim}")
    else:
        out.append(f"[page] {page['path']}: not found")

    db = report["problem_db"]
    if db:
        out.append(f"[problem-db] problems.yaml: entry found")
        out.append(f"  status: {db.get('status')} (last update {db.get('status_last_update')})")
        out.append(f"  informal: {db.get('informal_status')}   formal: {db.get('formal_status')}")
        out.append(f"  OEIS: {', '.join(db.get('oeis') or []) or 'none'}"
                   f"   tags: {', '.join(db.get('tags') or []) or 'none'}")
    else:
        out.append("[problem-db] problems.yaml: no entry")

    fc = report["fc"]
    if fc["found"]:
        commit = f" @ {fc['commit']}" if fc.get("commit") else ""
        out.append(f"[formal-conjectures] {fc['path']}{commit}: {len(fc['matches'])} match(es)")
        for match in fc["matches"][:20]:
            out.append(f"  - {match['path']} ({', '.join(match['reasons'])})")
        if len(fc["matches"]) > 20:
            out.append(f"  ... {len(fc['matches']) - 20} more")
    else:
        out.append(f"[formal-conjectures] {fc['path']}: no match")

    local = report["local_dir"]
    if local["found"]:
        out.append(f"[local-dir] {local['path']}/: {len(local['slugs'])} submission slug(s)")
        for slug, refs in sorted(local["slugs"].items()):
            shown = ", ".join(refs[:3]) + (f" (+{len(refs) - 3} more)" if len(refs) > 3 else "")
            out.append(f"  - {slug}: {shown}")
    else:
        out.append(f"[local-dir] {local['path']}/: no submission slug found")

    manifest = report["manifest"]
    if manifest["found"]:
        out.append(f"[submissions.jsonl] {len(manifest['entries'])} entry(ies)")
        for entry in manifest["entries"]:
            if "error" in entry:
                out.append(f"  - line {entry['line']}: {entry['error']}")
            else:
                out.append(f"  - #{entry.get('problem')} {entry.get('slug')} "
                           f"status={entry.get('status')} verdict={entry.get('verdict')} "
                           f"(line {entry['_line']})")
    else:
        out.append("[submissions.jsonl] no entry")

    for key in ("online", "oeis"):
        net = report.get(key)
        if not net:
            continue
        if net["ok"]:
            out.append(f"[{key}] {net['url']}: {net['status']}")
            for hit in net.get("hits", [])[:5]:
                if isinstance(hit, dict):
                    out.append(f"  - {hit['number']}: {hit['name']}")
                else:
                    out.append(f"  - {hit}")
        else:
            out.append(f"[{key}] {net['url']}: {net['status']} (unavailable)")

    found = report["found_sources"]
    if found:
        out.append("")
        out.append(f"VERDICT: references found ({', '.join(found)})")
    else:
        out.append("")
        out.append("VERDICT: no references found")
    if report["network_failed"]:
        out.append("NOTE: a requested network source was unavailable; nothing was invented.")
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description="Read-only novelty check for an Erdos problem number.")
    ap.add_argument("problem", type=int, help="Erdos problem number, e.g. 813")
    ap.add_argument("--offline", action="store_true",
                    help="only local sources (default when no network flag is given)")
    ap.add_argument("--online", action="store_true",
                    help="also fetch https://erdosproblemaday.com/submissions")
    ap.add_argument("--oeis", metavar="QUERY",
                    help="also query the OEIS JSON API (e.g. A000055 or a search string)")
    ap.add_argument("--cache-dir", type=Path, default=None,
                    help="cache directory for network responses (default: survey/webcache)")
    ap.add_argument("--refresh", action="store_true", help="ignore cached responses")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--erdos-root", type=Path, default=None, help=argparse.SUPPRESS)
    args = ap.parse_args(argv)

    if args.offline and (args.online or args.oeis):
        ap.error("--offline cannot be combined with --online or --oeis")

    root = (args.erdos_root or default_root()).resolve()
    if not (root / "problems.yaml").is_file():
        print(f"novelty_check: not an Erdos workspace: {root}", file=sys.stderr)
        return 2

    n = args.problem
    cache_dir = (args.cache_dir or (root / "survey" / "webcache")).resolve()

    report = {
        "problem": n,
        "root": str(root),
        "mode": "online" if (args.online or args.oeis) else "offline",
        "page": check_page(root, n),
        "problem_db": parse_problem_entry(root / "problems.yaml", n),
        "fc": check_fc(root, n),
        "local_dir": check_local_dir(root, n),
        "manifest": check_manifest(root, n),
    }
    network_failed = False
    if args.online:
        report["online"] = check_online(root, cache_dir, n, args.refresh)
        network_failed |= not report["online"]["ok"]
    if args.oeis:
        report["oeis"] = check_oeis(cache_dir, args.oeis, args.refresh)
        network_failed |= not report["oeis"]["ok"]

    found_sources = []
    if report["page"]["found"]:
        found_sources.append("page")
    if report["problem_db"]:
        found_sources.append("problem-db")
    if report["fc"]["found"]:
        found_sources.append("formal-conjectures")
    if report["local_dir"]["found"]:
        found_sources.append("local-dir")
    if report["manifest"]["found"]:
        found_sources.append("submissions.jsonl")
    for key in ("online", "oeis"):
        if report.get(key, {}).get("found"):
            found_sources.append(key)
    report["found_sources"] = found_sources
    report["network_failed"] = network_failed

    if network_failed:
        code = 2
    elif found_sources:
        code = 0
    else:
        code = 1

    if args.json:
        print(json.dumps({**report, "exit_code": code}, indent=2, sort_keys=True))
    else:
        print(render(report))
    return code


if __name__ == "__main__":
    sys.exit(main())
