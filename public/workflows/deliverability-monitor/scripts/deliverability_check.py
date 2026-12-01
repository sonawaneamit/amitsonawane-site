#!/usr/bin/env python3
"""Deliverability checks and dashboard. Standard library only.

Usage:
  python3 deliverability_check.py check stats.csv thresholds.json [--today YYYY-MM-DD]
  python3 deliverability_check.py dashboard stats.csv thresholds.json [--today YYYY-MM-DD]

stats.csv: date, domain, inbox, sent, bounced, complaints, replies
thresholds.json: window_days, min_sent, bounce_warn, bounce_pause, complaint_warn, complaint_pause
check prints CSV: scope, name, sent, bounce_rate_pct, complaint_rate_pct, reply_rate_pct, status, action
dashboard prints a markdown table per domain.
"""
import csv, datetime as dt, json, sys
from collections import defaultdict

def load(a):
    cfg = json.load(open(a[2], encoding="utf-8"))
    today = dt.date.fromisoformat(a[a.index("--today") + 1]) if "--today" in a else dt.date.today()
    start = today - dt.timedelta(days=cfg["window_days"] - 1)
    inbox, dom, dom_of = defaultdict(lambda: [0, 0, 0, 0]), defaultdict(lambda: [0, 0, 0, 0]), {}
    with open(a[1], newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            d = dt.date.fromisoformat(r["date"])
            if not (start <= d <= today):
                continue
            v = [int(r["sent"]), int(r["bounced"]), int(r["complaints"]), int(r["replies"])]
            for k, t in ((r["inbox"], inbox), (r["domain"], dom)):
                for i in range(4):
                    t[k][i] += v[i]
            dom_of[r["inbox"]] = r["domain"]
    return cfg, inbox, dom, dom_of

def status(cfg, v):
    sent, b, c, _ = v
    if sent < cfg["min_sent"]:
        return "low_volume", ""
    br, cr = b / sent, c / sent
    if br >= cfg["bounce_pause"] or cr >= cfg["complaint_pause"]:
        return "pause", "pause now"
    if br >= cfg["bounce_warn"] or cr >= cfg["complaint_warn"]:
        return "warn", "watch and check the list"
    return "ok", ""

def pct(n, d):
    return round(100 * n / d, 2) if d else 0.0

def main():
    a = sys.argv[1:]
    if len(a) < 3 or a[0] not in ("check", "dashboard"):
        sys.exit(__doc__)
    cfg, inbox, dom, dom_of = load(a)
    if a[0] == "check":
        w = csv.writer(sys.stdout, lineterminator="\n")
        w.writerow(["scope", "name", "sent", "bounce_rate_pct", "complaint_rate_pct", "reply_rate_pct", "status", "action"])
        for scope, t in (("inbox", inbox), ("domain", dom)):
            for k, v in sorted(t.items()):
                st, act = status(cfg, v)
                w.writerow([scope, k, v[0], pct(v[1], v[0]), pct(v[2], v[0]), pct(v[3], v[0]), st, act])
        return
    print(f"# Domain health (last {cfg['window_days']} days)\n")
    print("| Domain | Inboxes | Sent | Bounce % | Complaint % | Reply % | Status | Paused inboxes |")
    print("|---|---|---|---|---|---|---|---|")
    for d, v in sorted(dom.items()):
        boxes = sorted(i for i, dd in dom_of.items() if dd == d)
        paused = [i for i in boxes if status(cfg, inbox[i])[0] == "pause"]
        print(f"| {d} | {len(boxes)} | {v[0]} | {pct(v[1], v[0])} | {pct(v[2], v[0])} | {pct(v[3], v[0])} | {status(cfg, v)[0]} | {', '.join(paused) or 'none'} |")

if __name__ == "__main__":
    main()
