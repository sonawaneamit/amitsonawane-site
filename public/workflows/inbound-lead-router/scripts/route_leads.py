#!/usr/bin/env python3
"""Inbound lead routing and SLA checks. Standard library only.

Commands (both print CSV to stdout):
  route leads.csv rules.json
      leads.csv columns: lead_id, created_at (ISO, local time), country, icp_tier
      Applies ordered territory rules, round-robin inside the pool (skipping away owners and owners
      at max_open), and computes sla_due in business minutes.
  sla-check routed.csv responses.csv --now 2026-01-15T12:00
      responses.csv columns: lead_id, first_response_at (blank if none yet)
      Reports met, pending or breached and minutes to first response.
"""
import csv, json, sys, datetime as dt

def add_business_minutes(start, minutes, bh):
    t, left = start, minutes
    s_h, e_h, days = bh["start"], bh["end"], bh["days"]
    while True:
        day_start = t.replace(hour=s_h, minute=0, second=0, microsecond=0)
        day_end = t.replace(hour=e_h, minute=0, second=0, microsecond=0)
        if t.weekday() not in days or t >= day_end:
            t = (day_start + dt.timedelta(days=1)); continue
        if t < day_start:
            t = day_start
        room = (day_end - t).total_seconds() / 60
        if left <= room:
            return t + dt.timedelta(minutes=left)
        left -= room
        t = day_start + dt.timedelta(days=1)

def business_minutes_between(a, b, bh):
    if b <= a:
        return 0.0
    total, t = 0.0, a
    while t < b:
        day_start = t.replace(hour=bh["start"], minute=0, second=0, microsecond=0)
        day_end = t.replace(hour=bh["end"], minute=0, second=0, microsecond=0)
        if t.weekday() in bh["days"]:
            lo, hi = max(t, day_start), min(b, day_end)
            if hi > lo:
                total += (hi - lo).total_seconds() / 60
        t = day_start + dt.timedelta(days=1)
    return total

def route(leads_path, rules_path):
    rules = json.load(open(rules_path, encoding="utf-8"))
    pos, load = {}, {}
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(["lead_id", "created_at", "icp_tier", "territory", "pool", "owner", "reason", "sla_minutes", "sla_due"])
    with open(leads_path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            created = dt.datetime.fromisoformat(r["created_at"])
            terr, pool = "default", rules["default_pool"]
            for t in rules["territories"]:
                if all(r.get(k, "") in v for k, v in t["match"].items()):
                    terr, pool = t["name"], t["pool"]; break
            members, owner = rules["pools"][pool], None
            for _ in members:
                i = pos.get(pool, 0) % len(members); pos[pool] = pos.get(pool, 0) + 1
                cand = members[i]
                away = rules.get("away", {}).get(cand)
                if away and away[0] <= created.date().isoformat() <= away[1]:
                    continue
                if load.get(cand, 0) >= rules.get("max_open", {}).get(cand, 10**9):
                    continue
                owner = cand; break
            reason = f"territory {terr}, round-robin in {pool}" if owner else "no one available, send to review"
            if owner:
                load[owner] = load.get(owner, 0) + 1
            tier = r.get("icp_tier", "C") or "C"
            mins = rules["sla_minutes"].get(tier, rules["sla_minutes"]["C"])
            due = add_business_minutes(created, mins, rules["business_hours"])
            w.writerow([r["lead_id"], r["created_at"], tier, terr, pool, owner or "", reason, mins, due.isoformat(timespec="minutes")])

def sla_check(routed_path, resp_path, now, rules_path=None):
    resp = {}
    with open(resp_path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            resp[r["lead_id"]] = r["first_response_at"].strip()
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(["lead_id", "owner", "sla_due", "first_response_at", "status", "minutes_over_or_under"])
    with open(routed_path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            due = dt.datetime.fromisoformat(r["sla_due"])
            got = resp.get(r["lead_id"], "")
            when = dt.datetime.fromisoformat(got) if got else None
            if when:
                status = "met" if when <= due else "breached"
                diff = round((when - due).total_seconds() / 60)
            else:
                status = "breached" if now > due else "pending"
                diff = round((now - due).total_seconds() / 60)
            w.writerow([r["lead_id"], r["owner"], r["sla_due"], got, status, diff])

if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 3 or a[0] not in ("route", "sla-check"):
        sys.exit(__doc__)
    if a[0] == "route":
        route(a[1], a[2])
    else:
        now = dt.datetime.fromisoformat(a[a.index("--now") + 1]) if "--now" in a else dt.datetime.now()
        sla_check(a[1], a[2], now)
