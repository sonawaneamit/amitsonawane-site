---
title: "Inbound Lead Router"
slug: "inbound-lead-router"
theme: "GTM engineering"
theme_slug: "gtm-engineering"
theme_order: 7
order: 25
summary: "Assign every inbound lead to the right owner in seconds using territory rules and round-robin with capacity, start an SLA timer from the moment the lead arrives, and escalate when the first response is late."
---

# Inbound Lead Router

Assign every inbound lead to the right owner in seconds using territory rules and round-robin with capacity, start an SLA timer from the moment the lead arrives, and escalate when the first response is late.

| | |
|---|---|
| Theme | GTM engineering |
| Time | 1 day for the router, then a weekly SLA review |
| Works with | Any agent that can write code or configure a CRM workflow, a form tool or an automation platform. A list of owners and territories. |
| You get | A rules file, an assignment for every lead with the reason, an SLA due time that respects working hours and a breach report |

## When to use it

- Inbound leads sit in a queue until someone notices them.
- Territories are in a spreadsheet and assignment is manual.
- You cannot answer how fast you respond to a demo request.

## What you get

- `rules.json`: territories, pools, tier-based SLA minutes and business hours.
- `routed.csv`: owner, territory and SLA due time for every lead.
- `sla_report.csv`: met, pending or breached, with minutes to first response.
- An escalation path for breaches.

## Inputs

| Input | Example | Needed |
|---|---|---|
| Lead sources | Demo form, contact form, chat, event scans | Yes |
| Owners and capacity | Names, territories, out-of-office dates, max open leads | Yes |
| Territory definition | Country, state, segment, named accounts | Yes |
| SLA targets | Minutes to first response by tier and by business hours | Yes |

## How to run it

1. Load `SKILL.md` into your agent (paste it, attach it, or save it in your agent's skills folder).
2. Paste prompt 1 below with your placeholders filled in.
3. Answer the agent's questions, then review each output file before you act on it.

What the agent does:

1. **Define territories.** Order the rules so the first match wins.
2. **Define pools.** Who is in each pool and how many open leads each can hold.
3. **Match first.** Named accounts and existing owners before territories.
4. **Round-robin.** Rotate through the pool, skipping people who are away or full.
5. **Start the timer.** SLA due time counts business minutes from arrival.
6. **Escalate.** Warn at 75 percent of the SLA, escalate at breach, report weekly.

## Copy-paste prompts

### 1. Design the routing

Start here.

```text
Use the inbound-lead-router skill.
Owners: {{names and regions}}. Segments: {{segments}}. SLA targets: {{targets by tier}}. Business hours: {{hours and timezone}}.
Write rules.json with ordered territory rules, pools, capacity and the SLA. List the edge cases you need me to decide (existing customer, competitor, free-mail lead, outside territories).
```

### 2. Test on history

Before it goes live.

```text
Use the inbound-lead-router skill with rules.json.
Here are the last {{n}} leads: {{attach}}. Run scripts/route_leads.py route and show assignments per owner, per territory, and every lead that fell through to the default pool. Tell me what looks unfair or wrong.
```

### 3. Weekly SLA report

Every week.

```text
Use the inbound-lead-router skill.
Here are routed leads and first-response times: {{attach}}. Run scripts/route_leads.py sla-check, show met, pending and breached by owner and by tier, and list the three leads with the longest waits and why.
```

## Scoring rubric

**Router quality check (sample 30 leads)**

| Check | Pass |
|---|---|
| Every lead has an owner and a reason in under one minute of arrival | 100% |
| The same lead from two forms is not routed twice | 100% |
| Existing customers and open opportunities go to the account owner | 100% |
| Out-of-office owners get no new leads | 100% |
| SLA due time falls inside business hours | 100% |
| Breaches are escalated to a named person | 100% |

## Templates

**rules.json**

```json
{"business_hours": {"start": 9, "end": 17, "days": [0, 1, 2, 3, 4]},
 "sla_minutes": {"A": 15, "B": 60, "C": 240},
 "pools": {"na": ["ana", "bo"], "emea": ["cy"], "general": ["ana", "bo", "cy"]},
 "territories": [
   {"name": "north_america", "match": {"country": ["US", "CA"]}, "pool": "na"},
   {"name": "europe", "match": {"country": ["GB", "DE", "FR", "PT"]}, "pool": "emea"}
 ],
 "default_pool": "general",
 "away": {"bo": ["2026-01-12", "2026-01-16"]},
 "max_open": {"ana": 20, "bo": 20, "cy": 20}}
```

Weekdays are numbers: Monday is 0. Times in the data are in the team's local time.

## Scripts

Python 3, standard library only. No installs. Run them yourself or let your agent run them.

`route_leads.py` has two commands. Both print CSV to stdout.

```bash
python3 scripts/route_leads.py route leads.csv rules.json > routed.csv
python3 scripts/route_leads.py sla-check routed.csv responses.csv --now 2026-01-15T12:00 > sla_report.csv
```

`leads.csv` columns: `lead_id, created_at, country, icp_tier`. `responses.csv` columns: `lead_id, first_response_at`. Timestamps are ISO, like `2026-01-12T09:30`.

## Example files

Invented data that shows the format of each input and output.

- `examples/example-leads.csv`: Seven made-up leads.
- `examples/example-rules.json`: The rules used.
- `examples/example-routed.csv`: Output of `route`.
- `examples/example-responses.csv`: First response times.
- `examples/example-sla_report.csv`: Output of `sla-check`.
- `examples/example-notes.md`: What to read from the output.

## Troubleshooting and tips

- **Round-robin feels unfair.** Weight by capacity or by tier, not just by turn. Keep the weighting visible in rules.json.
- **Leads arrive at night.** The SLA clock should count business minutes. Otherwise every overnight lead is breached before anyone is online.
- **The same person submits twice.** Dedupe on email in a short window before routing (see crm-hygiene-pipeline).
- **Reps cherry-pick.** Make reassignment a logged action with a reason. Watch it in the weekly report.
- **Speed is not the only goal.** Track meeting rate by response time, so you learn how fast is fast enough for your buyers.

## Files in this folder

- `SKILL.md`: the skill file your agent follows
- `prompts.md`: the prompts above, on their own
- `examples/`: example inputs and outputs
- `scripts/`: `route_leads.py`
