---
title: "Multi-Channel Orchestrator"
slug: "multi-channel-orchestrator"
theme: "GTM engineering"
theme_slug: "gtm-engineering"
theme_order: 7
order: 32
summary: "Run one sequence across email, LinkedIn and calls so each person gets one coordinated touch at a time, and a reply, bounce, opt-out or booked meeting on any channel stops everything else, including for the rest of that account."
---

# Multi-Channel Orchestrator

Run one sequence across email, LinkedIn and calls so each person gets one coordinated touch at a time, and a reply, bounce, opt-out or booked meeting on any channel stops everything else, including for the rest of that account.

| | |
|---|---|
| Theme | GTM engineering |
| Time | 1 to 2 days for the first sequence, then a weekly review |
| Works with | Any agent that can write code or configure a sequencing tool and a CRM. Python 3 for the daily task builder. Human reps for LinkedIn and call tasks. |
| You get | A sequence definition, a daily task list per channel with caps, a suppression rule set that works across channels and accounts, and a weekly review |

## When to use it

- Email, LinkedIn and calls are run by different tools, and the same person gets all three on the same day.
- Someone replies by email and still gets a call task two days later.
- Two reps contact different people at one account without knowing it.

## What you get

- `sequence.json`: ordered steps with channel and day offsets, and daily caps per channel.
- `tasks.csv`: today's tasks per prospect and channel.
- `suppressed.csv`: who is not contacted today and the reason.
- A suppression rule set and a weekly review checklist.

## Inputs

| Input | Example | Needed |
|---|---|---|
| Prospects | Contact, account, start date, email, LinkedIn, phone | Yes |
| Sequence | Steps by channel and day | Yes |
| Events | Sent, replied, bounced, opted out, meeting booked, step done | Yes |
| Daily caps | Maximum tasks per channel per day | Yes |

## How to run it

1. Load `SKILL.md` into your agent (paste it, attach it, or save it in your agent's skills folder).
2. Paste prompt 1 below with your placeholders filled in.
3. Answer the agent's questions, then review each output file before you act on it.

What the agent does:

1. **Define the sequence.** Few steps, mixed channels, clear gaps between them.
2. **Collect events.** Every channel writes to one event log.
3. **Suppress first.** Replies, bounces, opt-outs, meetings and account-level holds stop everything.
4. **Pick today's tasks.** Due steps only, one touch per person per day, within caps.
5. **Hand off.** Email goes to the sending tool. LinkedIn and calls go to a person as tasks.
6. **Review.** Weekly: replies by channel and step, suppressions, caps.

## Copy-paste prompts

### 1. Design the sequence

Start here.

```text
Use the multi-channel-orchestrator skill.
Buyer: {{role}}. Offer: {{offer}}. Channels available: {{email, LinkedIn tasks, calls}}. Daily capacity per channel: {{numbers}}.
Write sequence.json with 4 to 6 steps, day offsets and the purpose of each step. Add the suppression rules, and mark every step that needs a human.
```

### 2. Build today's tasks

Every morning.

```text
Use the multi-channel-orchestrator skill with sequence.json.
Prospects: {{attach}}. Events: {{attach}}. Run scripts/orchestrate.py today with today's date. Show the tasks per channel and everyone who is suppressed with the reason. Do not send anything.
```

### 3. Weekly review

Every week.

```text
Use the multi-channel-orchestrator skill.
Here are last week's events: {{attach}}. Show replies and meetings per channel and per step, how many prospects were suppressed and why, and any prospect who got two touches on one day. Suggest one change to the sequence.
```

## Scoring rubric

**Orchestration check (sample 30 prospects)**

| Check | Pass |
|---|---|
| No prospect gets more than one touch a day | 100% |
| A reply on any channel stops every other step | 100% |
| An opt-out on any channel stops every channel immediately | 100% |
| A booked meeting suppresses all contacts at that account | 100% |
| Daily caps per channel are respected | 100% |
| LinkedIn and call steps are tasks for a human, not automation | 100% |

## Templates

**sequence.json**

```json
{"steps": [
   {"step": 1, "day": 0, "channel": "email"},
   {"step": 2, "day": 2, "channel": "linkedin"},
   {"step": 3, "day": 5, "channel": "call"},
   {"step": 4, "day": 9, "channel": "email"}
 ],
 "daily_caps": {"email": 100, "linkedin": 20, "call": 30},
 "stop_events": ["replied", "bounced", "opt_out", "meeting_booked"],
 "account_hold_events": ["meeting_booked", "opportunity_open"]}
```

Day is counted from each prospect's `start_date`. An `opt_out` stops that person on every channel. Account-level events stop every prospect at the account.

## Scripts

Python 3, standard library only. No installs. Run them yourself or let your agent run them.

`orchestrate.py` has one command that prints CSV to stdout.

```bash
python3 scripts/orchestrate.py today sequence.json prospects.csv events.csv --today 2026-01-15 > tasks.csv
```

`prospects.csv` columns: `prospect_id, name, account_domain, start_date`. `events.csv` columns: `prospect_id, account_domain, date, type, detail`. Mark a finished step with type `step_done` and the step number in `detail`.

## Example files

Invented data that shows the format of each input and output.

- `examples/example-sequence.json`: Four steps across three channels.
- `examples/example-prospects.csv`: Six made-up prospects.
- `examples/example-events.csv`: Made-up events.
- `examples/example-tasks.csv`: Output of `today`.
- `examples/example-notes.md`: What to read from the output.

## Troubleshooting and tips

- **Prospects feel spammed.** Lengthen the gaps and cut a step. Three well-timed touches beat six close together.
- **LinkedIn limits.** Keep LinkedIn actions as human tasks inside the platform's rules. Do not automate them with bots or scrapers.
- **Cap reached early.** Prioritise by ICP tier and signal score so the best prospects take the slots.
- **Two contacts at one account.** Decide if parallel threads are allowed. If not, hold the second contact until the first sequence ends.
- **Events arrive late.** Run suppression right before building tasks, and again before email sends.

## Files in this folder

- `SKILL.md`: the skill file your agent follows
- `prompts.md`: the prompts above, on their own
- `examples/`: example inputs and outputs
- `scripts/`: `orchestrate.py`
