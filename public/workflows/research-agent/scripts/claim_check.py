#!/usr/bin/env python3
"""Verify research claims against saved sources. Standard library only.

Usage:
  python3 claim_check.py verify claims.jsonl sources_dir > claim_report.csv

claims.jsonl: one JSON object per line: claim_id, claim, source_file, quote
Checks, in order:
  no_quote             quote is empty
  missing_source       source file not found in sources_dir
  quote_not_found      quote text is not in the source (case, spacing and quote marks ignored)
  number_not_in_quote  a number in the claim does not appear in the quote
  verified             all checks passed
A summary goes to stderr.
"""
import csv, json, os, re, sys
from collections import Counter

def norm(s):
    s = s.lower().replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    s = s.replace("\u2013", "-").replace("\u2014", "-")
    return re.sub(r"\s+", " ", s).strip()

def numbers(s):
    return {n.replace(",", "").rstrip(".") for n in re.findall(r"\d[\d,]*\.?\d*", s)}

def main(claims_path, src_dir):
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(["claim_id", "status", "notes"])
    tally = Counter()
    with open(claims_path, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            c = json.loads(line)
            quote, path = c.get("quote", ""), os.path.join(src_dir, c.get("source_file", ""))
            if not quote.strip():
                status, note = "no_quote", "a claim needs an exact quote"
            elif not os.path.isfile(path):
                status, note = "missing_source", c.get("source_file", "")
            else:
                text = norm(open(path, encoding="utf-8").read())
                if norm(quote) not in text:
                    status, note = "quote_not_found", "quote is not in the saved source"
                else:
                    missing = numbers(c["claim"]) - numbers(quote)
                    status, note = ("number_not_in_quote", "not in quote: " + ", ".join(sorted(missing))) if missing else ("verified", "")
            tally[status] += 1
            w.writerow([c["claim_id"], status, note])
    sys.stderr.write("summary: " + ", ".join(f"{k}={v}" for k, v in sorted(tally.items())) + "\n")

if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] != "verify":
        sys.exit(__doc__)
    main(sys.argv[2], sys.argv[3])
