#!/usr/bin/env python3
"""Daily task builder with cross-channel suppression. Standard library only.

Usage:
  python3 orchestrate.py today sequence.json prospects.csv events.csv [--today YYYY-MM-DD]
Prints CSV: prospect_id, name, channel, step, due_date, status, detail

sequence.json: steps[{step, day, channel}], daily_caps{channel: n}, stop_events[], account_hold_events[]
prospects.csv: prospect_id, name, account_domain, start_date  (an optional tier column sets cap priority)
events.csv:    prospect_id, account_domain, date, type, detail  (step_done with the step number in detail)
"""
import csv, datetime as dt, json, sys

def read(p):
    with open(p, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def main(a):
    seq = json.load(open(a[1], encoding="utf-8"))
    pros, ev = read(a[2]), read(a[3])
    today = dt.date.fromisoformat(a[a.index("--today") + 1]) if "--today" in a else dt.date.today()
    stop = set(seq.get("stop_events", ["replied", "bounced", "opt_out", "meeting_booked"]))
    hold = set(seq.get("account_hold_events", ["meeting_booked", "opportunity_open"]))
    done, stopped, opted, held = {}, {}, set(), {}
    for e in ev:
        pid = e["prospect_id"]
        if e["type"] == "step_done":
            done.setdefault(pid, set()).add(int(e["detail"]))
        if e["type"] in stop:
            stopped.setdefault(pid, e["type"])
        if e["type"] == "opt_out":
            opted.add(pid)
        if e["type"] in hold and e.get("account_domain"):
            held.setdefault(e["account_domain"].lower(), (e["type"], pid))
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(["prospect_id", "name", "channel", "step", "due_date", "status", "detail"])
    used, caps = {}, seq["daily_caps"]
    for p in sorted(pros, key=lambda r: (r.get("tier") or "Z", r["prospect_id"])):
        pid, acct = p["prospect_id"], p["account_domain"].lower()
        if pid in opted:
            w.writerow([pid, p["name"], "", "", "", "suppressed", "opt_out on any channel stops all channels"]); continue
        if pid in stopped:
            w.writerow([pid, p["name"], "", "", "", "suppressed", f"{stopped[pid]} on any channel"]); continue
        if acct in held and held[acct][1] != pid:
            w.writerow([pid, p["name"], "", "", "", "suppressed", f"account hold: {held[acct][0]} with another contact"]); continue
        start = dt.date.fromisoformat(p["start_date"])
        pending = [s for s in seq["steps"] if s["step"] not in done.get(pid, set()) and start + dt.timedelta(days=s["day"]) <= today]
        if not pending:
            continue
        s = min(pending, key=lambda s: s["step"])
        ch = s["channel"]
        if used.get(ch, 0) >= caps.get(ch, 10**9):
            w.writerow([pid, p["name"], ch, s["step"], (start + dt.timedelta(days=s["day"])).isoformat(), "deferred", f"{ch} daily cap reached"]); continue
        used[ch] = used.get(ch, 0) + 1
        who = "human task" if ch in ("linkedin", "call") else "send through the sending tool"
        w.writerow([pid, p["name"], ch, s["step"], (start + dt.timedelta(days=s["day"])).isoformat(), "task", who])

if __name__ == "__main__":
    if len(sys.argv) < 5 or sys.argv[1] != "today":
        sys.exit(__doc__)
    main(sys.argv[1:])
