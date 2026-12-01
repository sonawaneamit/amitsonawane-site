#!/usr/bin/env python3
"""Match visits to companies and score page intent. Standard library only.

Usage:
  python3 visitor_match.py match visits.csv ip_map.csv accounts.csv [--threshold 30] [--min-confidence 0.6]
Prints account_alerts CSV.

visits.csv:   visit_id, ts, ip, page, session_id
ip_map.csv:   cidr, company_domain, type (business, isp, cloud, vpn), confidence
accounts.csv: domain, owner, tier
Page weights default to a small built-in table; edit PAGE_WEIGHTS below or pass --weights weights.json.
Each distinct page counts once per company per day.
"""
import csv, ipaddress, json, sys

PAGE_WEIGHTS = {"/pricing": 25, "/demo": 30, "/security": 15, "/customers": 10, "/integrations": 8, "/blog": 2}

def main(a):
    thr = float(a[a.index("--threshold") + 1]) if "--threshold" in a else 30
    minc = float(a[a.index("--min-confidence") + 1]) if "--min-confidence" in a else 0.6
    weights = json.load(open(a[a.index("--weights") + 1])) if "--weights" in a else PAGE_WEIGHTS
    nets = []
    with open(a[2], newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            nets.append((ipaddress.ip_network(r["cidr"], strict=False), r))
    nets.sort(key=lambda t: t[0].prefixlen, reverse=True)
    accts = {}
    with open(a[3], newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            accts[r["domain"].lower()] = r
    agg = {}
    skipped = {"no_match": 0, "not_business": 0, "low_confidence": 0}
    with open(a[1], newline="", encoding="utf-8-sig") as f:
        for v in csv.DictReader(f):
            ip = ipaddress.ip_address(v["ip"].strip())
            hit = next((r for n, r in nets if ip in n), None)
            if hit is None:
                skipped["no_match"] += 1; continue
            if hit["type"] != "business":
                skipped["not_business"] += 1; continue
            if float(hit["confidence"]) < minc:
                skipped["low_confidence"] += 1; continue
            dom = hit["company_domain"].lower()
            g = agg.setdefault(dom, {"sessions": set(), "pages": [], "seen": set(), "score": 0.0, "conf": float(hit["confidence"])})
            g["sessions"].add(v["session_id"])
            day = v["ts"][:10]
            if (day, v["page"]) not in g["seen"]:
                g["seen"].add((day, v["page"])); g["pages"].append(v["page"])
                g["score"] += weights.get(v["page"], 0)
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(["company_domain", "sessions", "intent_score", "pages", "confidence", "on_target_list", "owner", "tier", "alert", "reason"])
    for dom, g in sorted(agg.items(), key=lambda kv: -kv[1]["score"]):
        acct = accts.get(dom)
        alert = "yes" if acct and g["score"] >= thr else "no"
        reason = ("score at or above threshold on a target account" if alert == "yes"
                  else "not on target list" if not acct else "score below threshold")
        w.writerow([dom, len(g["sessions"]), g["score"], " > ".join(g["pages"]), g["conf"], "yes" if acct else "no",
                    acct["owner"] if acct else "", acct["tier"] if acct else "", alert, reason])
    sys.stderr.write("skipped visits: " + ", ".join(f"{k}={v}" for k, v in skipped.items()) + "\n")

if __name__ == "__main__":
    if len(sys.argv) < 5 or sys.argv[1] != "match":
        sys.exit(__doc__)
    main(sys.argv[1:])
