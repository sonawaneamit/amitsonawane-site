#!/usr/bin/env python3
"""Detect champion moves and list warm-intro candidates. Standard library only.

Usage:
  python3 champion_moves.py moves champions.csv current.csv targets.csv [--connections connections.csv] [--wait-days 30]
Prints moves CSV.

champions.csv:   person_id, name, last_known_company (domain), last_known_title (optional), relationship, do_not_contact
current.csv:     person_id, current_company (domain), current_title, observed_date, source_url
targets.csv:     domain, tier
connections.csv: connector, company_domain, strength (1 to 3)
"""
import csv, datetime as dt, sys

def read(p):
    with open(p, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def main(a):
    champs, cur, targets = read(a[1]), {r["person_id"]: r for r in read(a[2])}, {r["domain"].lower(): r["tier"] for r in read(a[3])}
    conns = read(a[a.index("--connections") + 1]) if "--connections" in a else []
    wait = int(a[a.index("--wait-days") + 1]) if "--wait-days" in a else 30
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(["person_id", "name", "from_company", "to_company", "trigger", "priority", "act_on", "source_url", "warm_intros"])
    order = {"high": 0, "medium": 1, "low": 2, "none": 3}
    rows = []
    for c in champs:
        if (c.get("do_not_contact") or "").strip().lower() in ("1", "yes", "true"):
            continue
        now = cur.get(c["person_id"])
        old = c["last_known_company"].lower().strip()
        if not now or not now.get("current_company"):
            rows.append([c["person_id"], c["name"], old, "", "no_data", "none", "", "", ""]); continue
        new = now["current_company"].lower().strip()
        act = (dt.date.fromisoformat(now["observed_date"]) + dt.timedelta(days=wait)).isoformat()
        if new == old:
            trig = "same_company_new_role" if now.get("current_title") and now["current_title"] != c.get("last_known_title", "") else "no_change"
            pri = "low" if trig == "same_company_new_role" else "none"
        elif new in targets:
            trig, pri = "moved_to_target_account", "high" if targets[new] == "A" else "medium"
        else:
            trig, pri = "moved_to_other_company", "low"
        intros = ""
        if trig == "moved_to_target_account":
            cand = sorted([x for x in conns if x["company_domain"].lower() == new], key=lambda x: -int(x.get("strength") or 0))
            intros = "; ".join(f"{x['connector']} (strength {x['strength']})" for x in cand)
        rows.append([c["person_id"], c["name"], old, new, trig, pri, act if pri != "none" else "", now.get("source_url", ""), intros])
    for r in sorted(rows, key=lambda r: (order[r[5]], r[6])):
        w.writerow(r)

if __name__ == "__main__":
    if len(sys.argv) < 5 or sys.argv[1] != "moves":
        sys.exit(__doc__)
    main(sys.argv[1:])
