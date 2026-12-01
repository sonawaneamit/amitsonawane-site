#!/usr/bin/env python3
"""Rules baseline for reply classification, out-of-office date parsing and evaluation. Standard library only.

Commands:
  classify replies.csv [--today YYYY-MM-DD]
      Columns used: reply_id, subject, body. Prints CSV: reply_id, label, confidence, return_date, route.
  eval labelled.csv [--today YYYY-MM-DD]
      Same input plus true_label. Prints accuracy and precision and recall by label.
Labels: interested, referral, not_interested, opt_out, out_of_office, bounce, wrong_person, unknown.
"""
import csv, datetime as dt, re, sys
from collections import Counter

MONTHS = {m: i for i, m in enumerate("january february march april may june july august september october november december".split(), 1)}
MONTHS.update({m[:3]: i for m, i in list(MONTHS.items())})
RULES = [
    ("opt_out", ["unsubscribe", "remove me", "stop emailing", "do not contact", "don't contact", "take me off"]),
    ("bounce", ["mailer-daemon", "delivery status notification", "undeliverable", "address not found"]),
    ("out_of_office", ["out of office", "out of the office", "automatic reply", "auto-reply", "autoreply", "on leave", "away from my desk", "on vacation", "on holiday"]),
    ("wrong_person", ["wrong person", "not the right person", "no longer with", "no longer works", "left the company"]),
    ("referral", ["loop in", "looping in", "cc'ing", "copying", "better person", "reach out to my colleague", "speak to my colleague"]),
    ("not_interested", ["not interested", "no thanks", "no, thank", "not a fit", "not for us", "not looking"]),
    ("interested", ["interested", "send more", "book a", "set up a call", "let's talk", "lets talk", "demo", "pricing", "happy to chat", "tell me more"]),
]
ROUTES = {"interested": "#gtm-hot-replies", "referral": "#gtm-referrals", "not_interested": "close sequence",
          "opt_out": "suppress now", "out_of_office": "snooze until return date", "bounce": "mark invalid",
          "wrong_person": "fix CRM contact", "unknown": "#gtm-review"}

def parse_date(text, today):
    t = text.lower()
    m = re.search(r"(?:back|return(?:ing)?|until|till|away until)\s+(?:on\s+)?(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)?,?\s*(\d{4}-\d{2}-\d{2})", t)
    if m:
        return dt.date.fromisoformat(m.group(1))
    names = "|".join(sorted(MONTHS, key=len, reverse=True))
    pats = [rf"(?:back|return(?:ing)?|until|till)\s+(?:on\s+)?(?:\w+day,?\s+)?(\d{{1,2}})(?:st|nd|rd|th)?\s+(?:of\s+)?({names})\b",
            rf"(?:back|return(?:ing)?|until|till)\s+(?:on\s+)?(?:\w+day,?\s+)?({names})\.?\s+(\d{{1,2}})(?:st|nd|rd|th)?\b"]
    for i, p in enumerate(pats):
        m = re.search(p, t)
        if m:
            day, mon = (int(m.group(1)), MONTHS[m.group(2)]) if i == 0 else (int(m.group(2)), MONTHS[m.group(1)])
            for yr in (today.year, today.year + 1):
                try:
                    d = dt.date(yr, mon, day)
                except ValueError:
                    return None
                if d >= today:
                    return d
    return None

def classify(subject, body, today):
    text = (subject + " " + body).lower()
    for label, keys in RULES:
        if any(k in text for k in keys):
            rd = parse_date(text, today) if label == "out_of_office" else None
            conf = 0.95 if label in ("opt_out", "bounce", "out_of_office") else 0.8
            if "interested" in text and "not interested" not in text and label == "not_interested":
                conf = 0.5
            return label, conf, rd
    return "unknown", 0.3, None

def read(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2 or a[0] not in ("classify", "eval"):
        sys.exit(__doc__)
    today = dt.date.fromisoformat(a[a.index("--today") + 1]) if "--today" in a else dt.date.today()
    rows = read(a[1])
    out = [(r, *classify(r.get("subject", ""), r.get("body", ""), today)) for r in rows]
    if a[0] == "classify":
        w = csv.writer(sys.stdout, lineterminator="\n")
        w.writerow(["reply_id", "label", "confidence", "return_date", "route"])
        for r, label, conf, rd in out:
            w.writerow([r["reply_id"], label, conf, rd.isoformat() if rd else "", ROUTES[label]])
    else:
        ok = sum(1 for r, label, _, _ in out if label == r["true_label"])
        print(f"accuracy: {ok}/{len(out)} = {100 * ok / len(out):.0f}%")
        print("label, precision, recall (counts)")
        for lab in sorted(set(r["true_label"] for r in rows) | set(l for _, l, _, _ in out)):
            tp = sum(1 for r, l, _, _ in out if l == lab and r["true_label"] == lab)
            pred, true = Counter(l for _, l, _, _ in out)[lab], Counter(r["true_label"] for r in rows)[lab]
            p = f"{tp / pred:.2f}" if pred else "n/a"
            rc = f"{tp / true:.2f}" if true else "n/a"
            print(f"{lab}, {p}, {rc} (predicted {pred}, true {true})")
        print("misses:")
        for r, label, _, _ in out:
            if label != r["true_label"]:
                print(f"  {r['reply_id']}: predicted {label}, true {r['true_label']}")
