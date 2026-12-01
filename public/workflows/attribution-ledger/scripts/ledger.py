#!/usr/bin/env python3
"""Attribution ledger: stitch touches to opportunities and report cost per opportunity. Standard library only.

Usage:
  python3 ledger.py stitch touches.csv opps.csv [--lookback 90]
  python3 ledger.py report touches.csv opps.csv [--lookback 90]

touches.csv: touch_id, date, account_domain, channel, campaign, cost
opps.csv:    opp_id, account_domain, created_date, amount, first_meeting_date (may be blank)
Views: first touch (earliest in window), last touch (latest before created_date),
meeting-sourced (latest touch on or before first_meeting_date, in window).
Opportunities with no touch in the window are reported as 'untracked'.
"""
import csv, datetime as dt, sys
from collections import defaultdict

def read(p):
    with open(p, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def d(x):
    return dt.date.fromisoformat(x) if x and x.strip() else None

def stitch(touches, opps, look):
    seen, by = set(), defaultdict(list)
    for t in touches:
        if t["touch_id"] in seen:
            continue
        seen.add(t["touch_id"]); t["_d"] = d(t["date"]); by[t["account_domain"].lower()].append(t)
    out = []
    for o in opps:
        created, meet = d(o["created_date"]), d(o.get("first_meeting_date"))
        win = sorted([t for t in by.get(o["account_domain"].lower(), []) if created - dt.timedelta(days=look) <= t["_d"] <= created],
                     key=lambda t: (t["_d"], t["touch_id"]))
        ms = [t for t in win if meet and t["_d"] <= meet]
        out.append({"opp_id": o["opp_id"], "account_domain": o["account_domain"], "amount": o["amount"], "touches_in_window": len(win),
                    "path": " > ".join(f'{t["channel"]}:{t["campaign"]}' for t in win),
                    "first_touch": win[0]["campaign"] if win else "untracked",
                    "last_touch": win[-1]["campaign"] if win else "untracked",
                    "meeting_sourced": ms[-1]["campaign"] if ms else "untracked"})
    return out, by

def main():
    a = sys.argv[1:]
    if len(a) < 3 or a[0] not in ("stitch", "report"):
        sys.exit(__doc__)
    look = int(a[a.index("--lookback") + 1]) if "--lookback" in a else 90
    touches, opps = read(a[1]), read(a[2])
    st, _ = stitch(touches, opps, look)
    w = csv.writer(sys.stdout, lineterminator="\n")
    if a[0] == "stitch":
        cols = ["opp_id", "account_domain", "amount", "touches_in_window", "first_touch", "last_touch", "meeting_sourced", "path"]
        w.writerow(cols)
        for r in st:
            w.writerow([r[c] for c in cols])
        return
    cost, n = defaultdict(float), defaultdict(int)
    seen = set()
    for t in touches:
        if t["touch_id"] in seen:
            continue
        seen.add(t["touch_id"]); cost[t["campaign"]] += float(t["cost"] or 0); n[t["campaign"]] += 1
    camps = set(cost) | {"untracked"}
    w.writerow(["campaign", "touches", "cost", "opps_first_touch", "opps_last_touch", "opps_meeting_sourced", "pipeline_meeting_sourced", "cost_per_opp_meeting_sourced"])
    for c in sorted(camps):
        f = sum(1 for r in st if r["first_touch"] == c)
        l = sum(1 for r in st if r["last_touch"] == c)
        m = [r for r in st if r["meeting_sourced"] == c]
        pipe = sum(float(r["amount"] or 0) for r in m)
        w.writerow([c, n.get(c, 0), round(cost.get(c, 0), 2), f, l, len(m), round(pipe, 2),
                    round(cost.get(c, 0) / len(m), 2) if m and c != "untracked" else ""])

if __name__ == "__main__":
    main()
