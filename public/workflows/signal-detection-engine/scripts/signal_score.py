#!/usr/bin/env python3
"""Score accounts from an event log with time decay. Standard library only.

Usage:
  python3 signal_score.py events.csv weights.json [--today YYYY-MM-DD] > account_scores.csv

events.csv columns: account_domain, signal_type, event_date (YYYY-MM-DD), source_url, detail
weights.json: see README. Each signal has points and half_life_days.
Events older than window_days are ignored. Duplicate events (same account, type, source_url or detail, date) are counted once.
Only the newest max_events_per_type events per account and type are scored.
"""
import csv, json, sys, datetime as dt

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    today = dt.date.today()
    if "--today" in sys.argv:
        today = dt.date.fromisoformat(sys.argv[sys.argv.index("--today") + 1])
        args = [a for a in args if a != sys.argv[sys.argv.index("--today") + 1]]
    events_path, weights_path = args[0], args[1]
    cfg = json.load(open(weights_path, encoding="utf-8"))
    window = cfg.get("window_days", 90)
    cap = cfg.get("max_events_per_type", 3)
    tiers = cfg.get("tiers", {"hot": 50, "warm": 25})
    seen, by = set(), {}
    with open(events_path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            acct = r["account_domain"].strip().lower()
            typ = r["signal_type"].strip()
            if typ not in cfg["signals"]:
                continue
            d = dt.date.fromisoformat(r["event_date"].strip())
            age = (today - d).days
            if age < 0 or age > window:
                continue
            key = (acct, typ, d, (r.get("source_url") or r.get("detail") or "").strip())
            if key in seen:
                continue
            seen.add(key)
            by.setdefault((acct, typ), []).append((d, r.get("detail", "").strip()))
    out = {}
    for (acct, typ), evs in by.items():
        evs.sort(reverse=True)
        s = cfg["signals"][typ]
        for d, detail in evs[:cap]:
            age = (today - d).days
            pts = s["points"] * 0.5 ** (age / s["half_life_days"])
            o = out.setdefault(acct, {"score": 0.0, "reasons": [], "newest": d, "n": 0})
            o["score"] += pts; o["n"] += 1; o["newest"] = max(o["newest"], d)
            o["reasons"].append((pts, f"{typ} ({d.isoformat()})"))
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(["account_domain", "score", "tier", "top_signals", "newest_event_date", "event_count"])
    for acct, o in sorted(out.items(), key=lambda kv: -kv[1]["score"]):
        sc = round(o["score"], 1)
        tier = "hot" if sc >= tiers["hot"] else "warm" if sc >= tiers["warm"] else "watch"
        top = "; ".join(t for _, t in sorted(o["reasons"], reverse=True)[:2])
        w.writerow([acct, sc, tier, top, o["newest"].isoformat(), o["n"]])

if __name__ == "__main__":
    main()
