---
title: "Deliverability Monitor"
slug: "deliverability-monitor"
theme: "GTM engineering"
theme_slug: "gtm-engineering"
theme_order: 7
order: 31
summary: "Watch bounce and spam-complaint rates for every inbox and domain, warn early, pause an inbox automatically when it crosses your limit, and keep a plain domain health dashboard that anyone on the team can read."
---

# Deliverability Monitor

Watch bounce and spam-complaint rates for every inbox and domain, warn early, pause an inbox automatically when it crosses your limit, and keep a plain domain health dashboard that anyone on the team can read.

| | |
|---|---|
| Theme | GTM engineering |
| Time | Half a day for the checks, then a daily run |
| Works with | Any agent that can export send stats from your sending tool and call its pause action. Python 3 for the checks. Slack for alerts. |
| You get | A thresholds file, a per-inbox and per-domain status, a pause list, a daily alert and a markdown domain health dashboard |

## When to use it

- You send from several inboxes and domains and nobody watches them daily.
- A bad list has burned a domain before.
- You want pausing to happen at 2 a.m. without waiting for a person.

## What you get

- `thresholds.json`: warn and pause lines for bounce and complaint rates, with a minimum send count.
- `status.csv`: ok, warn or pause for every inbox and domain.
- A pause list: every inbox with status `pause`, in `status.csv`.
- `dashboard.md`: one table per domain with the numbers and the status.

## Inputs

| Input | Example | Needed |
|---|---|---|
| Send stats | Date, domain, inbox, sent, bounced, complaints, replies | Yes |
| Thresholds | Warn and pause lines for bounce and complaint rates | Yes |
| Postmaster data | Domain reputation and spam rate from the mailbox providers' tools | Optional |
| Pause method | The sending tool's pause action or API | Yes |

## How to run it

1. Load `SKILL.md` into your agent (paste it, attach it, or save it in your agent's skills folder).
2. Paste prompt 1 below with your placeholders filled in.
3. Answer the agent's questions, then review each output file before you act on it.

What the agent does:

1. **Pull the stats.** Daily export by inbox.
2. **Set the lines.** Warn first, pause second, with a minimum number of sends.
3. **Check.** Compute rates over a rolling window.
4. **Pause.** Pause the inbox automatically and tell a person.
5. **Diagnose.** Look at the list source, the message and the ramp before you resume.
6. **Resume slowly.** Restart at a lower volume and watch.

## Copy-paste prompts

### 1. Set up the monitor

Start here.

```text
Use the deliverability-monitor skill.
Our sending tool: {{tool}}. We send from {{n}} inboxes on {{n}} domains. Write thresholds.json with warn and pause lines for bounce and complaint rates, a minimum send count and a rolling window of {{days}} days. Explain each line in one sentence and tell me where the complaint numbers come from in our setup.
```

### 2. Run the daily check

Every day.

```text
Use the deliverability-monitor skill.
Here is the send export for the last {{days}} days: {{attach}}. Run scripts/deliverability_check.py check, list inboxes to pause, post a short alert to {{channel}} and write dashboard.md. Do not resume anything.
```

### 3. Diagnose a pause

After a pause.

```text
Use the deliverability-monitor skill.
Inbox {{inbox}} was paused for {{reason}}. Here are its sends for the last 14 days: {{attach}}. Check the list source, the share of new contacts, the message and the ramp. Give the three most likely causes with evidence, and a restart plan at a lower volume.
```

## Scoring rubric

**Monitor check**

| Check | Pass |
|---|---|
| Every sending inbox appears in the daily report | 100% |
| An inbox over the pause line is paused within a day | 100% |
| Pause actions are logged with the numbers that caused them | 100% |
| A person is told about every pause with the likely cause | 100% |
| Resumes happen at reduced volume and are logged | 100% |
| Thresholds are reviewed against provider guidance each quarter | Yes |

## Templates

**thresholds.json**

```json
{"window_days": 7,
 "min_sent": 50,
 "bounce_warn": 0.02,
 "bounce_pause": 0.05,
 "complaint_warn": 0.001,
 "complaint_pause": 0.003}
```

Large mailbox providers publish guidance on spam complaint rates: keep it under 0.10 percent and never reach 0.30 percent. The complaint lines above follow that guidance. Bounce lines are a common starting choice, not a rule: set yours from your own history.

## Scripts

Python 3, standard library only. No installs. Run them yourself or let your agent run them.

`deliverability_check.py` has two commands.

```bash
python3 scripts/deliverability_check.py check stats.csv thresholds.json --today 2026-01-15 > status.csv
python3 scripts/deliverability_check.py dashboard stats.csv thresholds.json --today 2026-01-15 > dashboard.md
```

`stats.csv` columns: `date, domain, inbox, sent, bounced, complaints, replies`. Rates are computed over the rolling window ending on `--today`. Inboxes under `min_sent` are shown as `low_volume` and never paused on rates alone.

## Example files

Invented data that shows the format of each input and output.

- `examples/example-stats.csv`: Made-up daily stats for four inboxes.
- `examples/example-thresholds.json`: The thresholds used.
- `examples/example-status.csv`: Output of `check`.
- `examples/example-dashboard.md`: Output of `dashboard`.
- `examples/example-notes.md`: What to read from the output.

## Troubleshooting and tips

- **Complaint data is missing.** Many sending tools do not show it. Use the mailbox providers' postmaster tools for domain-level spam rate, and treat a missing number as unknown, not as zero.
- **Bounce spikes after a new list.** Pause the list, not just the inbox. Verify emails before sending (waterfall-enrichment-router).
- **Everything is fine but replies fall.** Placement may be the problem. Run seed tests (inbox-infrastructure-stack) and check the message for spammy patterns.
- **Too many pauses.** Check whether the minimum send count is too low. Rates on 20 sends swing wildly.
- **Auto-resume is tempting.** Do not auto-resume. A person looks at the cause and restarts at lower volume.

## Files in this folder

- `SKILL.md`: the skill file your agent follows
- `prompts.md`: the prompts above, on their own
- `examples/`: example inputs and outputs
- `scripts/`: `deliverability_check.py`
