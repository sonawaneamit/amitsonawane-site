#!/usr/bin/env python3
"""Waterfall enrichment helpers. Standard library only.

Commands (both print CSV to stdout):
  analyze attempts.csv
      attempts.csv columns: record_id, field, provider, found (1/0), cost, confidence
      Prints per field and provider: attempts, hits, hit_rate, total_cost, cost_per_hit, avg_confidence,
      and a suggested rank per field (lowest cost per hit first, providers with no hits last).
  resolve results.csv order.json [--min-confidence 0.7]
      results.csv columns: record_id, field, provider, value, confidence, cost
      order.json: {"email": ["provider_a", "provider_b"], ...}
      Walks the providers in order for each record and field. Stops at the first value with
      confidence at or above the line. Cost counts only providers actually called before the stop.
"""
import csv, json, sys
from collections import defaultdict

def num(x, d=0.0):
    try:
        return float(x)
    except (TypeError, ValueError):
        return d

def analyze(path):
    st = defaultdict(lambda: {"n": 0, "hits": 0, "cost": 0.0, "conf": 0.0})
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            s = st[(r["field"], r["provider"])]
            s["n"] += 1; s["cost"] += num(r["cost"])
            if str(r["found"]).strip() in ("1", "true", "True"):
                s["hits"] += 1; s["conf"] += num(r["confidence"])
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(["field", "provider", "attempts", "hits", "hit_rate", "total_cost", "cost_per_hit", "avg_confidence", "rank_in_field"])
    fields = sorted({k[0] for k in st})
    for fld in fields:
        rows = []
        for (f2, p), s in st.items():
            if f2 != fld:
                continue
            cph = s["cost"] / s["hits"] if s["hits"] else None
            rows.append((cph if cph is not None else float("inf"), p, s, cph))
        rows.sort(key=lambda t: (t[0], t[1]))
        for rank, (_, p, s, cph) in enumerate(rows, 1):
            w.writerow([fld, p, s["n"], s["hits"], round(s["hits"] / s["n"], 2), round(s["cost"], 2),
                        "" if cph is None else round(cph, 2),
                        round(s["conf"] / s["hits"], 2) if s["hits"] else "", rank])

def resolve(path, order_path, line):
    order = json.load(open(order_path, encoding="utf-8"))
    answers = defaultdict(dict)
    ids = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            key = (r["record_id"], r["field"])
            if key not in ids:
                ids.append(key)
            answers[key][r["provider"]] = r
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(["record_id", "field", "value", "provider", "confidence", "status", "cost_spent"])
    for key in ids:
        spent, best = 0.0, None
        status, chosen = "no_data", None
        for p in order.get(key[1], []):
            a = answers[key].get(p)
            if a is None:
                continue
            spent += num(a["cost"])
            val, conf = (a.get("value") or "").strip(), num(a.get("confidence"))
            if val and (best is None or conf > num(best["confidence"])):
                best = a
            if val and conf >= line:
                status, chosen = "accepted", a
                break
        if chosen is None and best is not None:
            status, chosen = "needs_review", best
        if chosen:
            w.writerow([key[0], key[1], chosen["value"], chosen["provider"], chosen["confidence"], status, round(spent, 2)])
        else:
            w.writerow([key[0], key[1], "", "", "", status, round(spent, 2)])

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("analyze", "resolve"):
        sys.exit(__doc__)
    if a[0] == "analyze":
        analyze(a[1])
    else:
        line = float(a[a.index("--min-confidence") + 1]) if "--min-confidence" in a else 0.7
        resolve(a[1], a[2], line)
