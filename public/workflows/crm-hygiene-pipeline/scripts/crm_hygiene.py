#!/usr/bin/env python3
"""CRM hygiene checks. Standard library only. Reads CSV, prints CSV, never edits the input.

Commands:
  dedupe contacts.csv
      Columns used: contact_id, name, email, company, last_activity. Adds dup_of and dup_reason.
      Exact email matches and same-domain name matches (similarity >= 0.9) point to a survivor:
      the record with the newest last_activity, then the most filled fields.
  match contacts.csv accounts.csv
      accounts.csv columns: account_id, name, domain. Adds account_id, match_method, match_confidence.
  decay contacts.csv [--today YYYY-MM-DD] [--stale-days 180] [--dead-days 365]
      Uses the later of last_verified and last_activity. Adds record_status and next_action.
"""
import csv, datetime as dt, re, sys
from difflib import SequenceMatcher

FREE = {"gmail.com", "yahoo.com", "outlook.com", "hotmail.com", "icloud.com", "proton.me", "aol.com"}
ROLE = {"info", "sales", "support", "hello", "contact", "admin", "office", "team"}
SUFFIX = re.compile(r"\b(inc|llc|ltd|limited|gmbh|corp|corporation|co|company|plc|sa|bv)\b")

def read(p):
    with open(p, newline="", encoding="utf-8-sig") as f:
        r = csv.DictReader(f)
        return list(r), r.fieldnames or []

def emit(rows, cols):
    w = csv.DictWriter(sys.stdout, fieldnames=cols, lineterminator="\n"); w.writeheader(); w.writerows(rows)

def dom(email):
    return email.split("@")[-1].lower().strip() if "@" in email else ""

def norm_name(s):
    s = re.sub(r"[^a-z0-9 ]", " ", (s or "").lower())
    return re.sub(r"\s+", " ", SUFFIX.sub(" ", s)).strip()

def filled(r):
    return sum(1 for v in r.values() if v and str(v).strip())

def rank(r):
    return (r.get("last_activity") or "", filled(r))

def dedupe(path):
    rows, cols = read(path)
    for r in rows:
        r["dup_of"], r["dup_reason"] = "", ""
    people = [r for r in rows if r["email"].split("@")[0].lower() not in ROLE]
    groups = {}
    for r in people:
        groups.setdefault(r["email"].strip().lower(), []).append(r)
    for g in groups.values():
        if len(g) > 1:
            g.sort(key=rank, reverse=True)
            for r in g[1:]:
                r["dup_of"], r["dup_reason"] = g[0]["contact_id"], "same_email"
    left = [g[0] for g in groups.values()]
    for i, a in enumerate(left):
        for b in left[i + 1:]:
            if a["dup_of"] or b["dup_of"] or not dom(a["email"]) or dom(a["email"]) != dom(b["email"]) or dom(a["email"]) in FREE:
                continue
            if SequenceMatcher(None, norm_name(a["name"]), norm_name(b["name"])).ratio() >= 0.9:
                win, lose = (a, b) if rank(a) >= rank(b) else (b, a)
                lose["dup_of"], lose["dup_reason"] = win["contact_id"], "name_match_same_domain (review)"
    emit(rows, cols + ["dup_of", "dup_reason"])

def match(cpath, apath):
    rows, cols = read(cpath); accts, _ = read(apath)
    by_dom = {a["domain"].lower().strip(): a for a in accts if a.get("domain")}
    by_name = [(norm_name(a["name"]), a) for a in accts]
    for r in rows:
        d, hit = dom(r["email"]), None
        r["account_id"], r["match_method"], r["match_confidence"] = "", "unmatched", ""
        if d and d not in FREE:
            for ad, a in by_dom.items():
                if d == ad or d.endswith("." + ad):
                    hit = (a, "domain", "high"); break
        if not hit and norm_name(r.get("company")):
            best = max(by_name, key=lambda t: SequenceMatcher(None, norm_name(r["company"]), t[0]).ratio(), default=None)
            if best and SequenceMatcher(None, norm_name(r["company"]), best[0]).ratio() >= 0.88:
                hit = (best[1], "name", "medium")
        if hit:
            r["account_id"], r["match_method"], r["match_confidence"] = hit[0]["account_id"], hit[1], hit[2]
    emit(rows, cols + [c for c in ("account_id", "match_method", "match_confidence") if c not in cols])

def decay(path, a):
    rows, cols = read(path)
    today = dt.date.fromisoformat(a[a.index("--today") + 1]) if "--today" in a else dt.date.today()
    stale = int(a[a.index("--stale-days") + 1]) if "--stale-days" in a else 180
    dead = int(a[a.index("--dead-days") + 1]) if "--dead-days" in a else 365
    for r in rows:
        dates = [x for x in (r.get("last_verified"), r.get("last_activity")) if x]
        if not dates:
            r["record_status"], r["next_action"] = "dead", "archive (no activity or verification on record)"; continue
        age = (today - dt.date.fromisoformat(max(dates))).days
        if age >= dead:
            r["record_status"], r["next_action"] = "dead", "archive and suppress from sends"
        elif age >= stale:
            r["record_status"], r["next_action"] = "stale", "re-verify email and title"
        else:
            r["record_status"], r["next_action"] = "fresh", ""
    emit(rows, cols + ["record_status", "next_action"])

if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2 or a[0] not in ("dedupe", "match", "decay"):
        sys.exit(__doc__)
    dedupe(a[1]) if a[0] == "dedupe" else match(a[1], a[2]) if a[0] == "match" else decay(a[1], a[2:])
