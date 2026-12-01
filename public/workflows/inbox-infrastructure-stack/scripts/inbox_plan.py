#!/usr/bin/env python3
"""Inbox infrastructure planner and DNS checker. Standard library only.

Commands:
  plan --daily-sends N [--per-inbox-cap 30] [--inboxes-per-domain 3] [--spare-pct 20]
      Prints a sizing table as CSV.
  check domains.txt [--selectors google,selector1,selector2]
      Looks up MX, SPF, DKIM and DMARC for each domain through a public DNS-over-HTTPS resolver.
      Prints a CSV with pass, warn or fail per record. Needs internet.
  check --from-json answers.json
      Same evaluation on saved answers: {"domain": {"mx": [...], "txt": [...], "dmarc": [...], "dkim": {"selector": [...]}}}
"""
import csv, json, math, sys, urllib.request

def opt(args, name, default):
    return type(default)(args[args.index(name) + 1]) if name in args else default

def plan(a):
    sends = opt(a, "--daily-sends", 0)
    cap = opt(a, "--per-inbox-cap", 30)
    per = opt(a, "--inboxes-per-domain", 3)
    spare = opt(a, "--spare-pct", 20)
    base = math.ceil(sends / cap)
    inboxes = base + math.ceil(base * spare / 100)
    domains = math.ceil(inboxes / per)
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(["item", "value"])
    for k, v in [("daily_sends_target", sends), ("per_inbox_daily_cap", cap), ("inboxes_to_carry_volume", base),
                 ("spare_inboxes", inboxes - base), ("inboxes_total", inboxes), ("inboxes_per_domain", per),
                 ("sending_domains", domains), ("week_1_cold_sends", 0), ("week_2_cap_per_inbox", min(10, cap)),
                 ("week_3_cap_per_inbox", min(20, cap)), ("week_4_cap_per_inbox", cap)]:
        w.writerow([k, v])

def doh(name, rtype):
    url = f"https://dns.google/resolve?name={name}&type={rtype}"
    with urllib.request.urlopen(url, timeout=15) as r:
        return [x["data"].strip('"').replace('" "', "") for x in json.loads(r.read()).get("Answer", []) if x.get("type") in (15, 16)]

def lookups(spf):
    n = 0
    for t in spf.split()[1:]:
        t = t.lstrip("+-~?")
        head = t.split(":")[0].split("/")[0].split("=")[0]
        if head in ("include", "a", "mx", "ptr", "exists", "redirect"):
            n += 1
    return n

def evaluate(d, ans):
    rows = []
    spf = [t for t in ans.get("txt", []) if t.lower().startswith("v=spf1")]
    rows.append(("mx", "pass" if ans.get("mx") else "fail", "" if ans.get("mx") else "no MX records"))
    if len(spf) == 0:
        rows.append(("spf", "fail", "no SPF record"))
    elif len(spf) > 1:
        rows.append(("spf", "fail", "more than one SPF record"))
    else:
        s, n = spf[0], lookups(spf[0])
        note = []
        if not (s.endswith("~all") or s.endswith("-all")):
            note.append("should end in ~all or -all")
        if n > 10:
            note.append(f"{n} lookups, limit is 10")
        rows.append(("spf", "warn" if note else "pass", "; ".join(note)))
    dk = [sel for sel, v in ans.get("dkim", {}).items() if any("v=dkim1" in x.lower() or "p=" in x.lower() for x in v)]
    rows.append(("dkim", "pass" if dk else "fail", ("selector " + dk[0]) if dk else "no DKIM key at the tested selectors"))
    dm = [t for t in ans.get("dmarc", []) if t.lower().startswith("v=dmarc1")]
    if not dm:
        rows.append(("dmarc", "fail", "no DMARC record"))
    else:
        t = dm[0].lower().replace(" ", "")
        pol = next((p[2:] for p in t.split(";") if p.startswith("p=")), "none")
        note = [f"policy {pol}"] + ([] if "rua=" in t else ["no rua reporting address"])
        rows.append(("dmarc", "pass" if "rua=" in t else "warn", "; ".join(note)))
    return rows

def check(a):
    answers = {}
    if "--from-json" in a:
        answers = json.load(open(a[a.index("--from-json") + 1], encoding="utf-8"))
    else:
        sels = opt(a, "--selectors", "google,selector1,selector2,s1,s2,default,k1").split(",")
        for d in [l.strip() for l in open(a[0], encoding="utf-8") if l.strip()]:
            answers[d] = {"mx": doh(d, "MX"), "txt": doh(d, "TXT"), "dmarc": doh("_dmarc." + d, "TXT"),
                          "dkim": {s: doh(f"{s}._domainkey.{d}", "TXT") for s in sels}}
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(["domain", "record", "status", "notes"])
    for d, ans in answers.items():
        for rec, st, note in evaluate(d, ans):
            w.writerow([d, rec, st, note])

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("plan", "check"):
        sys.exit(__doc__)
    plan(a[1:]) if a[0] == "plan" else check(a[1:])
