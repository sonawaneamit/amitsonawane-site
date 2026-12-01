#!/usr/bin/env python3
"""Experiment harness: sample size, deterministic assignment and analysis. Standard library only.

Commands:
  size --baseline 0.05 --mde 0.02 [--alpha 0.05] [--power 0.8]
      People needed per arm for a two-sided two-proportion test (normal approximation).
  assign ids.csv --experiment NAME --variants control,b [--holdout-pct 10]
      ids.csv needs an id column. Prints id, group. Assignment is sha256(NAME:id) so it is repeatable.
  analyze results.csv [--expect control=45,b=45,holdout=10]
      results.csv: id, group, converted (1/0). Prints a split-health check, then each variant versus control
      and all treated versus holdout, with rates, difference, 95% interval and two-sided p-value.
"""
import csv, hashlib, math, sys
from statistics import NormalDist

N = NormalDist()

def opt(a, name, default=None, cast=str):
    return cast(a[a.index(name) + 1]) if name in a else default

def size(a):
    p1, mde = opt(a, "--baseline", cast=float), opt(a, "--mde", cast=float)
    alpha, power = opt(a, "--alpha", 0.05, float), opt(a, "--power", 0.8, float)
    p2 = p1 + mde
    za, zb = N.inv_cdf(1 - alpha / 2), N.inv_cdf(power)
    n = ((za + zb) ** 2 * (p1 * (1 - p1) + p2 * (1 - p2))) / (mde ** 2)
    print(f"baseline {p1:.3f}, smallest effect {mde:.3f} (to {p2:.3f}), alpha {alpha}, power {power}")
    print(f"people needed per arm: {math.ceil(n)}")

def assign(a):
    name = opt(a, "--experiment")
    variants = opt(a, "--variants").split(",")
    hold = opt(a, "--holdout-pct", 0.0, float) / 100
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(["id", "group"])
    with open(a[0], newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            u = int(hashlib.sha256(f"{name}:{r['id']}".encode()).hexdigest()[:12], 16) / 16 ** 12
            if u < hold:
                g = "holdout"
            else:
                g = variants[min(int((u - hold) / (1 - hold) * len(variants)), len(variants) - 1)]
            w.writerow([r["id"], g])

def chi2_sf(x, k):
    # upper tail of chi-square with k degrees of freedom via the regularised lower incomplete gamma series
    a, z = k / 2, x / 2
    if x <= 0:
        return 1.0
    term = total = 1.0 / a
    for n in range(1, 500):
        term *= z / (a + n)
        total += term
        if term < 1e-14 * total:
            break
    return max(0.0, 1.0 - math.exp(-z + a * math.log(z) - math.lgamma(a)) * total)

def compare(name, a, b):
    (n1, c1), (n2, c2) = a, b
    p1, p2 = c1 / n1, c2 / n2
    diff = p2 - p1
    se = math.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    pool = (c1 + c2) / (n1 + n2)
    sep = math.sqrt(pool * (1 - pool) * (1 / n1 + 1 / n2))
    z = diff / sep if sep else 0.0
    p = 2 * (1 - N.cdf(abs(z)))
    return (f"{name}: {p2 * 100:.2f}% ({c2}/{n2}) vs {p1 * 100:.2f}% ({c1}/{n1}); difference {diff * 100:+.2f} points, "
            f"95% interval {100 * (diff - 1.96 * se):+.2f} to {100 * (diff + 1.96 * se):+.2f}; p = {p:.3f}")

def analyze(a):
    g = {}
    with open(a[0], newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            n, c = g.get(r["group"], (0, 0))
            g[r["group"]] = (n + 1, c + int(r["converted"]))
    total = sum(n for n, _ in g.values())
    exp = opt(a, "--expect")
    if exp:
        want = {k: float(v) for k, v in (x.split("=") for x in exp.split(","))}
        s = sum(want.values())
        chi = sum((g.get(k, (0, 0))[0] - total * v / s) ** 2 / (total * v / s) for k, v in want.items())
        p = chi2_sf(chi, len(want) - 1)
        print("split health: " + ", ".join(f"{k} {g.get(k, (0, 0))[0]} (expected {total * v / s:.0f})" for k, v in want.items()))
        print(f"split check p = {p:.4f}: " + ("PASS" if p >= 0.001 else "FAIL, do not read the results until you find the cause"))
    else:
        print("split health: no --expect given, check counts by hand: " + ", ".join(f"{k} {n}" for k, (n, _) in g.items()))
    print()
    for k in sorted(g):
        if k not in ("control", "holdout"):
            print(compare(f"{k} vs control", g["control"], g[k]))
    if "holdout" in g:
        tn = sum(n for k, (n, _) in g.items() if k != "holdout")
        tc = sum(c for k, (_, c) in g.items() if k != "holdout")
        print(compare("all treated vs holdout", g["holdout"], (tn, tc)))

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("size", "assign", "analyze"):
        sys.exit(__doc__)
    {"size": size, "assign": assign, "analyze": analyze}[a[0]](a[1:])
