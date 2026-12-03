#!/usr/bin/env python3
"""Job alert sweep: checks companies' own careers pages for new jobs.

Reads preferences.json, checks the careers pages (Greenhouse, Ashby, Lever) of the
companies you list, keeps only jobs it has not seen before, screens them (level,
place, role, years of experience, optional US rules), scores fit against your
listed skills, then writes digest.md / jobs.csv and sends a Reminders alert.

All files live in the same folder as this script (or in the folder named by the
JOBALERT_HOME environment variable, if you set one).

Usage:
  jobalert.py                 normal sweep
  jobalert.py --dry-run       show how many careers pages are watched, change nothing
  jobalert.py --test-alert    send only a test reminder
"""
import argparse
import csv
import datetime as dt
import fcntl
import html as _html
import json
import os
import re
import ssl
import subprocess
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HOME_DIR = Path(os.environ.get("JOBALERT_HOME") or Path(__file__).resolve().parent).expanduser()
PREFS_FILE = HOME_DIR / "preferences.json"
COMPANIES_TXT = HOME_DIR / "companies.txt"
SEEN_FILE = HOME_DIR / "state" / "seen.json"
COMPANIES_FILE = HOME_DIR / "state" / "companies.json"
LOCK_FILE = HOME_DIR / "state" / ".lock"
DIGEST_FILE = HOME_DIR / "digest.md"
CSV_FILE = HOME_DIR / "jobs.csv"
LOG_FILE = HOME_DIR / "logs" / "jobalert.log"

WORKERS = 8  # careers pages checked at the same time
CSV_FIELDS = ["found_at", "job_id", "title", "company", "location", "country", "level",
              "fit", "tn", "tn_notes", "required_years", "posted_at", "link", "source"]


def now():
    return dt.datetime.now().replace(microsecond=0)


def log(msg):
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    line = f"{now().isoformat()} {msg}"
    with LOG_FILE.open("a") as f:
        f.write(line + "\n")
    print(line, flush=True)


def load_json(path, default):
    try:
        return json.loads(path.read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False))
    tmp.replace(path)


# ---------------- Filters and scoring ----------------

def level_of(title):
    t = title.lower()
    if re.search(r"\b(junior|jr\.?|entry[- ]level|entry|new grad|graduate|associate|early career)\b|\b(i|1)\b\s*$|\b(engineer|developer) (i|1)\b", t):
        return "junior"
    if re.search(r"\b(intermediate|mid[- ]?level|mid)\b|\b(ii|2)\b", t):
        return "intermediate"
    return "unspecified"


def required_years(text):
    """Smallest 'N+ years' / 'N-M years' requirement in a description, or None."""
    found = []
    for m in re.finditer(r"(\d{1,2})\s*\+?\s*(?:-|\u2013|to)?\s*(\d{1,2})?\s*\+?\s*years?", text.lower()):
        n = int(m.group(1))
        ctx = text.lower()[m.end(): m.end() + 60]
        if 0 < n < 20 and ("experience" in ctx or "exp" in ctx or "professional" in ctx or "industry" in ctx or "of " in ctx[:4]):
            found.append(n)
    return min(found) if found else None


def fit_score(text, skills):
    t = text.lower()
    hits = [s for s in skills if re.search(r"(?<![a-z0-9])" + re.escape(s) + r"(?![a-z0-9])", t)]
    return len(hits), hits


def area_country(location, locs):
    """Which wanted area a free-text location falls in: 'CA', 'US' or None."""
    l = (location or "").lower()
    for loc in locs:
        if any(m in l for m in loc["match"]):
            return loc["country"]
    if "remote" in l and "canada" in l:
        return "CA"
    return None


def too_old(posted, since):
    """True when a job's posting date is before `since` (YYYY-MM-DD) or unknown."""
    if not since:
        return False
    return not posted or str(posted)[:10] < since


NEGATION = re.compile(r"\b(no|not|never|cannot|unable|without)\b|n't\b")


def green_hit(pattern, text):
    """True when a green_regex pattern matches and the few words just before it do not say
    no or not. So "no visa sponsorship is available" does not count as visa-friendly."""
    for m in re.finditer(pattern, text):
        before = re.split(r"[.!?;]\s", text[max(0, m.start() - 25): m.start()])[-1]
        if not NEGATION.search(before):
            return True
    return False


def tn_screen(text, prefs, title=""):
    """Returns (status, notes). status: excluded | check | welcome | ok."""
    t = text.lower()
    rules = prefs["tn_screening"]
    blocks = [p for p in rules["exclude_regex"] if re.search(p, t)]
    if blocks:
        return "excluded", blocks
    notes = []
    risky = rules.get("risky_title_regex")
    if risky and re.search(risky, title, re.I) and not re.search(r"\bengineer", title, re.I):
        notes.append("title says Developer-type: TN works best if duties read as engineering")
    if any(green_hit(p, t) for p in rules.get("green_regex", [])):
        return "welcome", notes + ["mentions TN/sponsorship/relocation support"]
    cautions = [p for p in rules["caution_regex"] if re.search(p, t)]
    if cautions:
        return "check", notes + ["no-sponsorship wording: TN needs only an offer letter; confirm with recruiter"]
    return "ok", notes


# ---------------- Alerts ----------------

def notify(title, message):
    def esc(s):
        return s.replace("\\", "\\\\").replace('"', '\\"')
    subprocess.run(["osascript", "-e", f'display notification "{esc(message)}" with title "{esc(title)}" sound name "Glass"'],
                   capture_output=True, timeout=15)


def reminder(list_name, title, body, delay_seconds=60):
    """Create an iCloud reminder that fires shortly, so the iPhone shows a notification."""
    script = '''on run argv
  set theTitle to item 1 of argv
  set theBody to item 2 of argv
  set listName to item 3 of argv
  set delaySecs to (item 4 of argv) as integer
  tell application "Reminders"
    if (name of every list) does not contain listName then
      set acct to first account
      repeat with a in every account
        if name of a is "iCloud" then set acct to a
      end repeat
      make new list at acct with properties {name:listName}
    end if
    set d to (current date) + delaySecs
    tell list listName to make new reminder with properties {name:theTitle, body:theBody, due date:d, remind me date:d}
  end tell
end run'''
    err = ""
    start_reminders()
    for attempt in range(3):
        try:
            p = subprocess.run(["osascript", "-e", script, title, body, list_name, str(delay_seconds)],
                               capture_output=True, text=True, timeout=90)
        except subprocess.TimeoutExpired:
            return False, "timed out (macOS may be waiting for Reminders permission)"
        if p.returncode == 0:
            return True, ""
        err = p.stderr.strip()
        # -609 "Connection is invalid" / -600 "not running": start Reminders again and retry
        start_reminders()
    return False, err


def start_reminders(wait_seconds=8):
    """Start Reminders in the background and let it finish loading before it is asked anything.

    On recent macOS, asking a Reminders app that is still starting up for a list by name
    makes it crash, so it is opened the normal way first and given a few seconds.
    """
    running = subprocess.run(["pgrep", "-x", "Reminders"], capture_output=True).returncode == 0
    if running:
        return
    subprocess.run(["open", "-g", "-a", "Reminders"], capture_output=True)
    time.sleep(wait_seconds)


def alert_text(matches, top_n):
    us = sum(1 for m in matches if m["country"] == "US")
    lines = [f"Job alert: {len(matches)} new match(es) ({len(matches) - us} Canada, {us} US)"]
    for i, j in enumerate(sorted(matches, key=lambda m: -m["fit"])[:top_n], 1):
        tn = {"check": " [TN: check sponsorship]", "welcome": " [TN-friendly]"}.get(j["tn"], "")
        lvl = f" ({j['level']})" if j["level"] != "unspecified" else ""
        lines.append(f"\n{i}. {j['title']}{lvl} - {j['company']}, {j['location']}{tn}\n{j['link']}")
    if len(matches) > top_n:
        lines.append(f"\n+{len(matches) - top_n} more in digest.md")
    return "\n".join(lines)


# ---------------- Company careers pages (free public job-board APIs) ----------------

UA = {"User-Agent": "jobalert/1.0 (personal job alerts)"}
SUFFIXES = r"\b(inc|incorporated|ltd|limited|llc|corp|corporation|co|company|plc|gmbh|sa|ulc|lp|llp|group|holdings|canada|usa|us)\b"
_CAFILE = next((p for p in (os.environ.get("SSL_CERT_FILE"), "/etc/ssl/cert.pem") if p and os.path.exists(p)), None)
_SSL = ssl.create_default_context(cafile=_CAFILE) if _CAFILE else ssl.create_default_context()


def norm_company(name):
    return re.sub(r"[^a-z0-9]+", " ", (name or "").lower()).strip()


def unreachable(status):
    """True when a request failed because of the network or the site, not because the page is missing."""
    return status == 0 or status == 429 or status >= 500


def http_json(url, timeout=20):
    """Returns (status, data). Status 0 means no answer (for example, no internet)."""
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout, context=_SSL) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, None
    except Exception:
        return 0, None


def slug_candidates(name):
    base = re.sub(SUFFIXES, " ", norm_company(name))
    words = [w for w in base.split() if w]
    if not words:
        return []
    out = ["".join(words), "-".join(words)]
    if len(words) > 1 and len(words[0]) >= 4:
        out.append(words[0])  # only trusted when the board's own name matches (Greenhouse)
    return list(dict.fromkeys(out))


def resolve_company(name):
    """Find the company's careers board. Returns (ats, slug, failed): ats and slug are None
    when no board was found, and failed is True when a site could not be reached."""
    cands = slug_candidates(name)
    full = cands[:2]
    target = re.sub(SUFFIXES, " ", norm_company(name)).replace(" ", "")
    failed = False
    for slug in cands:
        st, d = http_json(f"https://boards-api.greenhouse.io/v1/boards/{slug}")
        failed = failed or unreachable(st)
        if st == 200 and d:
            board = re.sub(SUFFIXES, " ", norm_company(d.get("name", ""))).replace(" ", "")
            if board and (board == target or board.startswith(target) or target.startswith(board)):
                return "greenhouse", slug, False
    for slug in full:
        st, d = http_json(f"https://api.ashbyhq.com/posting-api/job-board/{slug}")
        failed = failed or unreachable(st)
        if st == 200 and d and d.get("jobs"):
            return "ashby", slug, False
        st, d = http_json(f"https://api.lever.co/v0/postings/{slug}?mode=json&limit=1")
        failed = failed or unreachable(st)
        if st == 200 and isinstance(d, list) and d:
            return "lever", slug, False
    return None, None, failed


def strip_html(text):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", _html.unescape(_html.unescape(text or "")))).strip()


def board_jobs(ats, slug):
    """Normalized jobs from a company's public board, or None if the board could not be read."""
    out, st = [], 0
    if ats == "greenhouse":
        st, d = http_json(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs?content=true", 40)
        for j in (d or {}).get("jobs", []):
            out.append({"id": f"gh:{slug}:{j.get('id')}", "title": j.get("title") or "",
                        "location": (j.get("location") or {}).get("name") or "", "link": j.get("absolute_url") or "",
                        "posted": (j.get("first_published") or "")[:10],
                        "desc": strip_html(j.get("content"))})
    elif ats == "ashby":
        st, d = http_json(f"https://api.ashbyhq.com/posting-api/job-board/{slug}", 40)
        for j in (d or {}).get("jobs", []):
            if j.get("isListed") is False:
                continue
            locs = [j.get("location") or ""] + [x.get("location", "") for x in j.get("secondaryLocations") or [] if isinstance(x, dict)]
            if j.get("isRemote"):
                locs.append("Remote")
            out.append({"id": f"ab:{slug}:{j.get('id')}", "title": j.get("title") or "", "location": " / ".join(l for l in locs if l),
                        "link": j.get("jobUrl") or "", "posted": (j.get("publishedAt") or "")[:10],
                        "desc": j.get("descriptionPlain") or strip_html(j.get("descriptionHtml"))})
    elif ats == "lever":
        st, d = http_json(f"https://api.lever.co/v0/postings/{slug}?mode=json", 40)
        for j in d if isinstance(d, list) else []:
            cat = j.get("categories") or {}
            locs = [cat.get("location") or ""] + list(cat.get("allLocations") or [])
            created = j.get("createdAt")
            posted = dt.datetime.fromtimestamp(created / 1000).date().isoformat() if isinstance(created, (int, float)) else ""
            extra = " ".join(strip_html(x.get("content")) for x in j.get("lists") or [] if isinstance(x, dict))
            out.append({"id": f"lv:{slug}:{j.get('id')}", "title": j.get("text") or "", "location": " / ".join(dict.fromkeys(l for l in locs if l)),
                        "link": j.get("hostedUrl") or "", "posted": posted,
                        "desc": ((j.get("descriptionPlain") or "") + " " + extra).strip()})
    return out if st == 200 else None


def company_names(prefs, applied):
    """Company names from watch_companies, companies.txt and (if turned on) the applications tracker."""
    names = list(prefs.get("watch_companies") or [])
    if COMPANIES_TXT.exists():
        names += [l.split("#")[0].strip() for l in COMPANIES_TXT.read_text().splitlines()]
    if prefs.get("watch_tracker_companies"):
        names += [c["name"] for c in applied["companies"].values() if c.get("name")]
    return names


def add_names(companies, names, stamp):
    """Add names that are not on the watchlist yet."""
    for name in names:
        n = norm_company(name)
        if n and n not in companies:
            companies[n] = {"name": name, "added": stamp.isoformat()}


def lookup_due(c, stamp):
    """True when a company's careers page should be looked up: never tried, or not found 30+ days ago."""
    if c.get("ats"):
        return False
    chk = c.get("checked")
    return not chk or (stamp - dt.datetime.fromisoformat(chk)).days >= 30


def resolve_due(companies, stamp, limit=300):
    """Look up careers pages for companies that are due, 8 at a time.
    Returns (how many were found, how many could not be looked up because a site did not answer)."""
    todo = [(n, c) for n, c in companies.items() if lookup_due(c, stamp)][:limit]
    if not todo:
        return 0, 0
    with ThreadPoolExecutor(max_workers=WORKERS) as ex:
        found = list(ex.map(lambda nc: (nc, resolve_company(nc[1]["name"])), todo))
    newly = failed_n = 0
    for (n, c), (ats, slug, failed) in found:
        if ats:
            c["checked"] = stamp.isoformat()
            c["ats"], c["slug"] = ats, slug
            newly += 1
        elif failed:
            failed_n += 1  # not marked as checked, so the next sweep tries again
        else:
            c["checked"] = stamp.isoformat()  # not found: try again in 30 days
    return newly, failed_n


# ---------------- Applications tracker (optional) ----------------

def read_xlsx(path, sheet_name):
    """Rows (lists of strings) from one sheet of an .xlsx file, standard library only."""
    import zipfile
    import xml.etree.ElementTree as ET
    m = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    r_ns = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
    with zipfile.ZipFile(path) as z:
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall(m + "si"):
                shared.append("".join(t.text or "" for t in si.iter(m + "t")))
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        target = None
        for sh in wb.find(m + "sheets"):
            if sh.get("name") == sheet_name:
                rid = sh.get(r_ns + "id")
                for rel in rels:
                    if rel.get("Id") == rid:
                        target = rel.get("Target").lstrip("/")
        if not target:
            return []
        target = target if target.startswith("xl/") else "xl/" + target
        rows = []
        for row in ET.fromstring(z.read(target)).find(m + "sheetData"):
            vals = {}
            for c in row:
                ref = re.match(r"[A-Z]+", c.get("r", "A")).group(0)
                col = 0
                for ch in ref:
                    col = col * 26 + ord(ch) - 64
                v, t = c.find(m + "v"), c.get("t")
                if t == "s" and v is not None:
                    vals[col] = shared[int(v.text)]
                elif t == "inlineStr":
                    vals[col] = "".join(x.text or "" for x in c.iter(m + "t"))
                else:
                    vals[col] = v.text if v is not None else ""
            rows.append([vals.get(i, "") for i in range(1, (max(vals) if vals else 0) + 1)])
        return rows


def job_key_from_url(url):
    """The job's own ID from a Greenhouse, Lever or Ashby job link, or None."""
    u = (url or "").lower()
    for pat in (r"greenhouse\.io/.*/jobs/(\d+)", r"gh_jid=(\d+)", r"jobs\.lever\.co/[^/]+/([0-9a-f-]{36})",
                r"jobs\.ashbyhq\.com/[^/]+/([0-9a-f-]{36})"):
        mm = re.search(pat, u)
        if mm:
            return mm.group(1)
    return None


def norm_title(t):
    return re.sub(r"[^a-z0-9]+", " ", (t or "").lower()).strip()


def load_applied(conf):
    """Jobs already applied to, from the user's tracker spreadsheet."""
    out = {"keys": set(), "pairs": set(), "companies": {}, "count": 0, "error": None}
    if not conf or not conf.get("path"):
        return out
    try:
        rows = read_xlsx(os.path.expanduser(conf["path"]), conf.get("sheet", "Applications"))
    except Exception as e:  # missing file, no permission, file open in Excel, ...
        out["error"] = f"{type(e).__name__}: {e}"
        return out
    hdr_i = next((i for i, r in enumerate(rows) if "Company" in r), None)
    if hdr_i is None:
        out["error"] = "no header row with 'Company'"
        return out
    hdr = rows[hdr_i]
    col = {name: hdr.index(name) for name in hdr if name}
    def cell(r, name):
        i = col.get(name)
        return (r[i] if i is not None and i < len(r) else "") or ""
    for r in rows[hdr_i + 1:]:
        company = cell(r, "Company").strip()
        if not company:
            continue
        out["count"] += 1
        role, url, status = cell(r, "Role"), cell(r, "Job Posting URL"), cell(r, "Status")
        date = cell(r, "Application Date")
        if re.fullmatch(r"\d+(\.\d+)?", date or ""):
            date = (dt.date(1899, 12, 30) + dt.timedelta(days=int(float(date)))).isoformat()
        k = job_key_from_url(url)
        if k:
            out["keys"].add(k)
        n = norm_company(company)
        if role and role.lower() not in ("not specified", "n/a", "-"):
            out["pairs"].add(n + "|" + norm_title(role))
        c = out["companies"].setdefault(n, {"n": 0, "last": "", "status": "", "name": company})
        c["n"] += 1
        if date >= c["last"]:
            c["last"], c["status"] = date, status
    return out


def applied_check(j, applied):
    """Returns ('applied', None) to skip, or (None, note-or-None)."""
    raw = j["job_id"].split(":")[-1]
    if raw in applied["keys"] or (job_key_from_url(j.get("link")) or "-") in applied["keys"]:
        return "applied", None
    n = norm_company(j["company"])
    if f"{n}|{norm_title(j['title'])}" in applied["pairs"]:
        return "applied", None
    c = applied["companies"].get(n)
    if c:
        return None, f"you applied to {j['company']} before ({c['n']} role(s), last {c['last'] or '?'}, {c['status'] or 'status?'})"
    return None, None


# ---------------- Results ----------------

def write_outputs(matches, stamp, summary):
    # Sweeps with no matches are only recorded in the log, so the digest stays short.
    if not matches:
        return
    # digest.md: newest sweep first
    rows = sorted(matches, key=lambda j: (-j["fit"], j["country"], j["title"]))
    lines = [f"## {stamp:%Y-%m-%d %H:%M}: {len(rows)} new match(es)", "", summary, ""]
    if rows:
        lines += ["| Fit | Role | Company | Location | Level | TN | Notes | Posted |", "|---|---|---|---|---|---|---|---|"]
        for j in rows:
            tn = {"n/a": "-", "ok": "✅ no blockers", "welcome": "🟢 TN/sponsor/relocation mentioned", "check": "⚠️ check sponsorship wording",
                  "unknown": "❔ no description"}.get(j["tn"], j["tn"])
            title = j["title"].replace("|", "/")
            lines.append(f"| {j['fit']} | [{title}]({j['link']}) | {j['company'].replace('|', '/')} | "
                         f"{j['location']} | {j['level']} | {tn} | {'; '.join(j.get('tn_notes', [])).replace('|', '/')} | {j.get('posted_at') or ''} |")
    lines.append("")
    old = DIGEST_FILE.read_text() if DIGEST_FILE.exists() else ""
    header = "# Job alerts\n\nNewest sweep first. Settings: preferences.json. Full history: jobs.csv.\n\n"
    body = old[len(header):] if old.startswith(header) else old
    DIGEST_FILE.write_text(header + "\n".join(lines) + "\n" + body)

    new_file = not CSV_FILE.exists()
    with CSV_FILE.open("a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS, extrasaction="ignore")
        if new_file:
            w.writeheader()
        for j in rows:
            w.writerow({**j, "found_at": stamp.isoformat(), "tn_notes": "; ".join(j.get("tn_notes", []))})


def screen(j, desc, prefs, applied):
    """Check one job against the description-based rules. Fills in its fields and returns
    a reason to skip it, or None to keep it."""
    reason = None
    desc = (desc or "").strip()
    yrs = required_years(desc) if desc else None
    j["required_years"] = yrs if yrs is not None else ""
    if yrs is not None and yrs > prefs["seniority"]["max_required_years"]:
        reason = f"needs {yrs}+ years"
    us = j["country"] == "US"
    if us and prefs.get("tn_screening"):
        if desc:
            j["tn"], j["tn_notes"] = tn_screen(desc, prefs, j["title"])
            if j["tn"] == "excluded":
                reason = "TN blocker: " + ", ".join(j["tn_notes"])
        else:
            j["tn"], j["tn_notes"] = "unknown", []
    else:
        j["tn"], j["tn_notes"] = "n/a", []
    # Optional restricted_work rules (for example clearance or export control wording): US jobs only.
    rw = prefs.get("restricted_work", {}) if us else {}
    text = (j["title"] + " " + j["company"] + " " + desc).lower()
    hits = [p for p in rw.get("exclude_regex", []) if re.search(p, text)]
    if hits:
        reason = "restricted (DoD/export control): " + ", ".join(hits)
    elif not desc and us:
        j["tn_notes"].append("no description read: check for DoD/ITAR/EAR before applying")
    elif any(re.search(p, text) for p in rw.get("caution_regex", [])):
        j["tn_notes"].append("defence/CUI context: confirm no clearance or export-control requirement")
    j["fit"], _ = fit_score(j["title"] + " " + desc, prefs["skills_for_fit_score"])
    if not reason:
        a, note = applied_check(j, applied)
        if a:
            reason = "already applied"
        elif note:
            j["tn_notes"].append(note)
    return reason


def main():
    ap = argparse.ArgumentParser(
        description="Check the careers pages of the companies you watch for new jobs, "
                    "save matches to digest.md and jobs.csv, and send an alert.")
    ap.add_argument("--dry-run", action="store_true",
                    help="show how many careers pages are watched and how many names wait to be looked up; change nothing")
    ap.add_argument("--test-alert", action="store_true", help="only send a test reminder")
    args = ap.parse_args()
    if args.test_alert:
        prefs = load_json(PREFS_FILE, {})
        list_name = prefs.get("notify", {}).get("reminders_list", "Job Alerts")
        if not list_name:
            log("Phone alerts are off (reminders_list is empty), so no test reminder was sent.")
            return
        ok, err = reminder(list_name, "Test: scheduled job alerts can reach your phone",
                           "Sent the same way the scheduler sends real alerts. You can delete this.", 60)
        log("Test reminder created" if ok else f"Test reminder failed: {err}")
        return

    prefs = load_json(PREFS_FILE, None)
    if not prefs:
        log(f"Missing or invalid settings file: {PREFS_FILE}. Run the JSON check from the guide.")
        sys.exit(1)
    locs = [dict(l, country="CA") for l in prefs["locations"].get("canada", [])] + \
           [dict(l, country="US") for l in prefs["locations"].get("usa", [])]
    applied = load_applied(prefs.get("applied_tracker"))
    stamp = now()

    if args.dry_run:
        companies = load_json(COMPANIES_FILE, {})
        add_names(companies, company_names(prefs, applied), stamp)
        watched_n = sum(1 for c in companies.values() if c.get("ats"))
        waiting = sum(1 for c in companies.values() if lookup_due(c, stamp))
        print(f"Company careers pages watched: {watched_n}. Names waiting to be looked up: {waiting}"
              + (" (the next sweep looks them up)." if waiting else "."))
        return

    LOCK_FILE.parent.mkdir(parents=True, exist_ok=True)
    lock = LOCK_FILE.open("w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        log("Another sweep is running; exiting.")
        return

    log("Sweep start")
    seen = load_json(SEEN_FILE, {})
    title_ok = re.compile(prefs["role_title_regex"], re.I)
    title_bad = re.compile(prefs["seniority"]["exclude_title_regex"], re.I)
    since = prefs.get("posted_since") or ""
    if applied["error"]:
        log(f"Could not read the applied-jobs tracker: {applied['error']}")
    elif (prefs.get("applied_tracker") or {}).get("path"):
        log(f"Tracker: {applied['count']} applications loaded")

    # Watchlist: add new names, then look up careers pages that are due
    companies = load_json(COMPANIES_FILE, {})
    add_names(companies, company_names(prefs, applied), stamp)
    newly, lookup_failed = resolve_due(companies, stamp)
    if lookup_failed:
        log(f"Could not reach the careers sites to look up {lookup_failed} company name(s). "
            "Check your internet connection. The next sweep tries them again.")

    # Check every watched careers page, 8 at a time
    watched = [(n, c) for n, c in companies.items() if c.get("ats")]
    with ThreadPoolExecutor(max_workers=WORKERS) as ex:
        boards = list(ex.map(lambda nc: (nc, board_jobs(nc[1]["ats"], nc[1]["slug"])), watched))

    candidates = {}
    stats = {"new_jobs": 0, "too_old": 0, "already_applied": 0}
    pair_seen = {k[5:] for k in seen if k.startswith("pair:")}
    baseline = 0
    yesterday = (stamp.date() - dt.timedelta(days=1)).isoformat()
    unread = [c["name"] for (n, c), jobs in boards if jobs is None]
    if unread:
        log(f"Could not read {len(unread)} careers page(s) this sweep: {', '.join(unread)}. "
            "The next sweep tries them again.")
    for (n, c), jobs in boards:
        jobs = jobs or []
        first_check = not c.get("watching_since")
        if jobs:
            c.setdefault("watching_since", stamp.date().isoformat())
        for job in jobs:
            jid, title = job["id"], job["title"]
            if jid in seen or jid in candidates:
                continue
            if first_check and (not job["posted"] or job["posted"] < yesterday):
                # First look at this company: jobs that were already open are recorded, not alerted
                seen[jid] = {"t": stamp.isoformat(), "skip": "baseline"}
                baseline += 1
                continue
            pair = f"{n}|{title.lower()}"
            if title_bad.search(title) or not title_ok.search(title):
                seen[jid] = {"t": stamp.isoformat(), "skip": "title"}
                continue
            country = area_country(job["location"], locs)
            if not country:
                seen[jid] = {"t": stamp.isoformat(), "skip": "area"}
                continue
            if too_old(job["posted"], since):
                stats["too_old"] += 1
                seen[jid] = {"t": stamp.isoformat(), "skip": "old"}
                continue
            if pair in pair_seen:
                seen[jid] = {"t": stamp.isoformat(), "skip": "duplicate"}
                continue
            pair_seen.add(pair)
            stats["new_jobs"] += 1
            candidates[jid] = {"job_id": jid, "title": title, "company": c["name"], "location": job["location"],
                               "country": country, "link": job["link"], "posted_at": job["posted"],
                               "source": "company site (" + c["ats"] + ")", "level": level_of(title), "desc": job["desc"]}

    # Read each description: years of experience, optional US rules, applied tracker, fit score
    matches = []
    for jid, j in candidates.items():
        desc = j.pop("desc", "")
        reason = screen(j, desc, prefs, applied)
        if reason == "already applied":
            stats["already_applied"] += 1
        if reason:
            seen[jid] = {"t": stamp.isoformat(), "skip": reason, "title": j["title"]}
            continue
        seen[jid] = {"t": stamp.isoformat(), "match": True, "title": j["title"]}
        matches.append(j)

    for j in candidates.values():
        seen["pair:" + norm_company(j["company"]) + "|" + j["title"].lower()] = stamp.isoformat()
    save_json(COMPANIES_FILE, companies)
    save_json(SEEN_FILE, seen)
    log(f"Companies: {len(companies)} known, {len(watched)} careers pages watched ({newly} found this sweep; "
        f"{baseline} already-open jobs recorded on first checks)")
    summary = f"Checked {len(watched)} company careers pages ({stats['new_jobs']} new jobs there). "
    if since:
        summary += f"Skipped {stats['too_old']} posted before {since}. "
    summary += f"Skipped {stats['already_applied']} already applied."
    write_outputs(matches, stamp, summary)
    log(f"Sweep done: {len(matches)} new matches. {summary}")

    nconf = prefs["notify"]
    if matches and nconf.get("macos_notification"):
        top = max(matches, key=lambda j: j["fit"])
        us = sum(1 for m in matches if m["country"] == "US")
        notify(f"{len(matches)} new job match(es)",
               f"{len(matches) - us} Canada, {us} US. Top: {top['title']} at {top['company']} ({top['location']})")
    if matches and nconf.get("reminders_list"):
        us = sum(1 for m in matches if m["country"] == "US")
        ok, err = reminder(nconf["reminders_list"], f"{len(matches)} new job matches ({len(matches) - us} CA, {us} US)",
                           alert_text(matches, nconf.get("alert_top_n", 5)))
        log("Reminder created" if ok else f"Reminder failed: {err}")


if __name__ == "__main__":
    main()
