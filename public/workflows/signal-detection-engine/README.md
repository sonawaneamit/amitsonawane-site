---
title: "Signal Detection Engine"
slug: "signal-detection-engine"
theme: "GTM engineering"
theme_slug: "gtm-engineering"
theme_order: 7
order: 20
summary: "Watch job changes, funding and hiring for the accounts you care about, send each event into one log through webhooks, score the signals with decay, and tell sales which accounts to act on today and why."
---

# Signal Detection Engine

Watch job changes, funding and hiring for the accounts you care about, send each event into one log through webhooks, score the signals with decay, and tell sales which accounts to act on today and why.

| | |
|---|---|
| Theme | GTM engineering |
| Time | 1 to 2 days for a first version, then a 30-minute weekly review |
| Works with | Any agent that can write code or configure automations. A CRM or spreadsheet. A few signal sources you already have access to. |
| You get | One event log, a decay-based intent score per account, and a daily short list with the reason attached |

## When to use it

- You send outreach with no reason to contact someone now, and replies are low.
- Signals live in five tools and nobody checks them together.
- You want sales to see 10 accounts with a reason, not 1,000 with none.

## What you get

- `weights.json`: the signal types you track, where each comes from, and its weight and half-life.
- A webhook receiver or import job that writes every event to one `events` table.
- `account_scores.csv`: a score, a tier and the top reasons per account.
- A daily digest of accounts that crossed a tier line, each with a source link.

## Inputs

| Input | Example | Needed |
|---|---|---|
| Account list | Target accounts with domains, from your CRM or TAM list | Yes |
| Signal sources | Job change tracker, funding feed, job boards, your own web analytics | Yes |
| What sales acts on | A champion moved, a hiring spike, a funding round | Yes |
| Where the score goes | CRM field, Slack channel, spreadsheet | Yes |

## How to run it

1. Load `SKILL.md` into your agent (paste it, attach it, or save it in your agent's skills folder).
2. Paste prompt 1 below with your placeholders filled in.
3. Answer the agent's questions, then review each output file before you act on it.

What the agent does:

1. **Choose signals.** Pick 5 to 8 that match how your customers actually buy.
2. **Capture events.** Webhooks where the source has them, a scheduled pull where it does not.
3. **Normalise.** Every event becomes the same row: account, type, date, source link.
4. **Score with decay.** Newer events count more. Old ones fade.
5. **Tier and route.** Hot, warm, watch. Push hot accounts to a human with the reason.
6. **Review weekly.** Check which signals preceded real conversations and adjust weights.

## Copy-paste prompts

### 1. Design my signals

Start here.

```text
Use the signal-detection-engine skill.
We sell {{product}} to {{buyer role}} at {{account type}}. Our best deals started when: {{describe 3 to 5 real examples}}.
Sources I can use: {{tools and feeds you have}}.
Propose 5 to 8 signal types with a source, a weight and a half-life for each, and write weights.json. Ask up to 5 questions if something is unclear.
```

### 2. Build the capture

After weights.json is approved.

```text
Use the signal-detection-engine skill with weights.json.
Build the event capture for {{stack: for example Cloudflare Workers, n8n, Zapier, a Python script}}. Write to {{events table or sheet}}. Include the idempotency key, signature check for webhooks, and a retry path. Show me a test event going through.
```

### 3. Score and review

Weekly.

```text
Use the signal-detection-engine skill.
Here is events.csv for the last 90 days: {{attach}}. Run scripts/signal_score.py with weights.json weights, show the top 20 accounts and the reasons, and list any signal type that fired more than 10 times without a single reply or meeting.
```

## Scoring rubric

**Signal quality check (sample 20 events and 10 top accounts)**

| Check | Pass |
|---|---|
| Every event has an account, type, date and source link | 100% |
| No duplicate events for the same thing | 100% |
| Sampled events are real and attached to the right account | 95%+ |
| Top 10 accounts each show at least one signal under 30 days old | 100% |
| Each signal type has been compared with replies or meetings at least once a quarter | Yes |

## Templates

**weights.json (the signals config the script reads)**

```json
{"window_days": 90,
 "max_events_per_type": 3,
 "signals": {
   "champion_job_change": {"points": 30, "half_life_days": 45},
   "funding_round":       {"points": 20, "half_life_days": 60},
   "hiring_relevant_role":{"points": 15, "half_life_days": 30},
   "pricing_page_visit":  {"points": 25, "half_life_days": 7},
   "competitor_mention":  {"points": 10, "half_life_days": 30}
 },
 "tiers": {"hot": 50, "warm": 25}}
```

Weights are a starting guess. Replace them with what your own win data says (see the ICP scoring model and attribution ledger workflows).

## Scripts

Python 3, standard library only. No installs. Run them yourself or let your agent run them.

`signal_score.py` reads an event log and a weights file and prints a scored account list.

```bash
python3 scripts/signal_score.py events.csv weights.json > account_scores.csv
python3 scripts/signal_score.py events.csv weights.json --today 2026-01-15 > account_scores.csv
```

`--today` fixes the reference date so results can be repeated.

## Example files

Invented data that shows the format of each input and output.

- `examples/example-events.csv`: A small event log with one duplicate.
- `examples/example-weights.json`: The weights used.
- `examples/example-account_scores.csv`: Real output of the script.
- `examples/example-notes.md`: What to read from the output.

## Troubleshooting and tips

- **A signal fires on everything.** Lower its points or add a filter (role, seniority, company size). A signal that is always on carries no information.
- **Scores bunch at the top.** Cap events per type, which the script does with `max_events_per_type`, so one noisy source cannot dominate.
- **Webhook sends the same event twice.** Build an idempotency key from source, account, type and date, and ignore repeats.
- **Sales ignores the digest.** Cut it to the top 10 and put the reason in one line. A long list is the same as no list.
- **A source has no API.** Use its export, an alert email you parse, or a weekly manual check. Do not scrape against the site's terms.

## Files in this folder

- `SKILL.md`: the skill file your agent follows
- `prompts.md`: the prompts above, on their own
- `examples/`: example inputs and outputs
- `scripts/`: `signal_score.py`
