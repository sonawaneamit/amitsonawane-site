#!/usr/bin/env python3
"""TAM builder helpers. Standard library only. Both commands print CSV to stdout.

lookalike seeds.csv universe.csv --features industry,country,employees
    Adds lookalike_score (0 to 1) and is_seed. Text features score as the share of seeds with the same value.
    Numeric features score by closeness to the seed median on a log scale (within 5x counts as partial).
coverage universe_scored.csv exclusions.csv contacts.csv [--min-score 0.6] [--segment country]
    Funnel by segment: universe, excluded, addressable, in_fit, covered, coverage_pct.
All files need a domain column.
"""
import csv, math, statistics, sys

def read(p):
    with open(p, newline="", encoding="utf-8-sig") as f:
        r = csv.DictReader(f)
        return list(r), r.fieldnames or []

def num(x):
    try:
        return float(str(x).replace(",", ""))
    except ValueError:
        return None

def lookalike(seeds_p, uni_p, feats):
    seeds, _ = read(seeds_p); uni, cols = read(uni_p)
    seed_domains = {s["domain"].lower() for s in seeds}
    prof = {}
    for f in feats:
        vals = [s[f] for s in seeds if s.get(f, "").strip()]
        if vals and all(num(v) is not None for v in vals):
            prof[f] = ("num", statistics.median(num(v) for v in vals))
        else:
            prof[f] = ("cat", {v.lower(): sum(1 for x in vals if x.lower() == v.lower()) / len(vals) for v in vals})
    for u in uni:
        parts = []
        for f in feats:
            kind, p = prof[f]
            v = u.get(f, "")
            if kind == "num":
                x = num(v)
                parts.append(0.0 if not x or x <= 0 or p <= 0 else max(0.0, 1 - abs(math.log(x / p)) / math.log(5)))
            else:
                parts.append(p.get(v.strip().lower(), 0.0))
        u["lookalike_score"] = round(sum(parts) / len(parts), 3)
        u["is_seed"] = "yes" if u["domain"].lower() in seed_domains else ""
    uni.sort(key=lambda r: -r["lookalike_score"])
    w = csv.DictWriter(sys.stdout, fieldnames=cols + ["lookalike_score", "is_seed"], lineterminator="\n")
    w.writeheader(); w.writerows(uni)

def coverage(uni_p, excl_p, contacts_p, a):
    thr = float(a[a.index("--min-score") + 1]) if "--min-score" in a else 0.6
    seg = a[a.index("--segment") + 1] if "--segment" in a else None
    uni, _ = read(uni_p)
    excl = {r["domain"].lower() for r in read(excl_p)[0]}
    have = {r["domain"].lower() for r in read(contacts_p)[0]}
    out = {}
    for u in uni:
        key = u.get(seg, "all") if seg else "all"
        o = out.setdefault(key, dict(universe=0, excluded=0, addressable=0, in_fit=0, covered=0))
        d = u["domain"].lower(); o["universe"] += 1
        if d in excl or u.get("is_seed") == "yes":
            o["excluded"] += 1; continue
        o["addressable"] += 1
        if float(u["lookalike_score"]) >= thr:
            o["in_fit"] += 1
            if d in have:
                o["covered"] += 1
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(["segment", "universe", "excluded", "addressable", "in_fit", "covered", "coverage_pct"])
    tot = dict(universe=0, excluded=0, addressable=0, in_fit=0, covered=0)
    for k, o in sorted(out.items()):
        for m in tot:
            tot[m] += o[m]
        w.writerow([k, *[o[m] for m in tot], round(100 * o["covered"] / o["in_fit"], 1) if o["in_fit"] else ""])
    w.writerow(["TOTAL", *[tot[m] for m in tot], round(100 * tot["covered"] / tot["in_fit"], 1) if tot["in_fit"] else ""])

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("lookalike", "coverage"):
        sys.exit(__doc__)
    if a[0] == "lookalike":
        lookalike(a[1], a[2], a[a.index("--features") + 1].split(","))
    else:
        coverage(a[1], a[2], a[3], a)
