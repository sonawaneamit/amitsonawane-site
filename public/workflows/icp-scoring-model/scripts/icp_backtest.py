#!/usr/bin/env python3
"""ICP scoring and backtest. Standard library only.

Commands (both print CSV to stdout):
  score accounts.csv icp.json
      Adds icp_score, icp_tier and icp_matched (names of matched rules).
  backtest accounts.csv icp.json
      Needs a 'won' column (1 or 0). Prints win rate by tier and win rate and lift by rule, with counts.

icp.json: {"version": "...", "rules": [{"name", "column", "op", "value", "points"}], "tiers": {"A": 70, "B": 40}}
Operators: between, in, contains_any, not_empty, equals.
"""
import csv, json, sys

def read(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def test(rule, raw):
    v = (raw or "").strip().lower()
    op, target = rule["op"], rule.get("value")
    if op == "not_empty":
        return bool(v)
    if op == "in":
        return v in [str(t).lower() for t in target]
    if op == "contains_any":
        return any(str(t).lower() in v for t in target)
    if op == "equals":
        return v == str(target).lower()
    if op == "between":
        try:
            return target[0] <= float(v.replace(",", "")) <= target[1]
        except ValueError:
            return False
    raise ValueError("unknown op " + op)

def score_rows(rows, icp):
    tiers = icp.get("tiers", {"A": 70, "B": 40})
    for r in rows:
        pts, hit = 0, []
        for rule in icp["rules"]:
            if test(rule, r.get(rule["column"], "")):
                pts += rule["points"]; hit.append(rule["name"])
        r["icp_score"] = pts
        r["icp_tier"] = "A" if pts >= tiers["A"] else "B" if pts >= tiers["B"] else "C"
        r["icp_matched"] = " ".join(hit)
    return rows

def pct(w, n):
    return "" if n == 0 else round(100 * w / n, 1)

def main():
    a = sys.argv[1:]
    if len(a) < 3 or a[0] not in ("score", "backtest"):
        sys.exit(__doc__)
    rows = read(a[1]); icp = json.load(open(a[2], encoding="utf-8"))
    score_rows(rows, icp)
    w = csv.writer(sys.stdout, lineterminator="\n")
    if a[0] == "score":
        cols = list(rows[0].keys()) if rows else []
        wr = csv.DictWriter(sys.stdout, fieldnames=cols, lineterminator="\n"); wr.writeheader()
        for r in sorted(rows, key=lambda r: -r["icp_score"]):
            wr.writerow(r)
        return
    rows = [r for r in rows if (r.get("won") or "").strip() in ("0", "1")]
    w.writerow(["kind", "name", "accounts", "wins", "win_rate_pct", "other_accounts", "other_wins", "other_win_rate_pct", "lift"])
    for t in ("A", "B", "C"):
        s = [r for r in rows if r["icp_tier"] == t]
        wins = sum(int(r["won"]) for r in s)
        w.writerow(["tier", t, len(s), wins, pct(wins, len(s)), "", "", "", ""])
    for rule in icp["rules"]:
        m = [r for r in rows if rule["name"] in r["icp_matched"].split()]
        o = [r for r in rows if rule["name"] not in r["icp_matched"].split()]
        mw, ow = sum(int(r["won"]) for r in m), sum(int(r["won"]) for r in o)
        lift = "" if not m or not o or ow == 0 else round((mw / len(m)) / (ow / len(o)), 2)
        w.writerow(["rule", rule["name"], len(m), mw, pct(mw, len(m)), len(o), ow, pct(ow, len(o)), lift])

if __name__ == "__main__":
    main()
