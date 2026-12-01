---
title: "Inbox Infrastructure Stack"
slug: "inbox-infrastructure-stack"
theme: "GTM engineering"
theme_slug: "gtm-engineering"
theme_order: 7
order: 22
summary: "Plan and set up the sending side of outbound: separate sending domains, inboxes spread across them, SPF, DKIM and DMARC, a slow warmup, and placement tests before a single real prospect gets an email."
---

# Inbox Infrastructure Stack

Plan and set up the sending side of outbound: separate sending domains, inboxes spread across them, SPF, DKIM and DMARC, a slow warmup, and placement tests before a single real prospect gets an email.

| | |
|---|---|
| Theme | GTM engineering |
| Time | 1 to 2 days of setup, then 2 to 3 weeks of warmup before real sends |
| Works with | Any agent that can write DNS records and read provider docs. A registrar, a mailbox provider and a sending tool. Python 3 for the planner and checker. |
| You get | A sizing plan, a DNS record set per domain, a warmup ramp, a pass or fail check per domain and a placement test log |

## When to use it

- You plan to send cold or lifecycle email at a volume one inbox cannot carry.
- You want outbound kept away from your main company domain.
- You have set up domains before and still cannot say if they are configured correctly.

## What you get

- `plan.csv`: how many inboxes and domains you need for your daily volume, with spares.
- A DNS checklist per domain: MX, SPF, DKIM, DMARC, and the redirect from the sending domain to your website.
- A warmup ramp by week with per-inbox daily caps.
- `dns_report.csv`: pass, warn or fail per domain.
- A placement test log: where seed emails landed, by provider.

## Inputs

| Input | Example | Needed |
|---|---|---|
| Target daily sends | 200 first emails per day across all inboxes | Yes |
| Main domain | yourcompany.com, kept out of cold sending | Yes |
| Mailbox provider and sending tool | One you already use or have approval to buy | Yes |
| Sender names and signatures | Real people who will answer replies | Yes |

## How to run it

1. Load `SKILL.md` into your agent (paste it, attach it, or save it in your agent's skills folder).
2. Paste prompt 1 below with your placeholders filled in.
3. Answer the agent's questions, then review each output file before you act on it.

What the agent does:

1. **Size it.** Daily volume divided by a conservative per-inbox cap, plus spares.
2. **Buy and name domains.** Close variants of the brand, on a separate registrar account from the main domain.
3. **Authenticate.** MX, SPF, DKIM and DMARC on every domain.
4. **Create inboxes.** A few per domain, real sender names, a web redirect and a simple page.
5. **Warm up.** Slow ramp, real replies and a hard cap on cold volume at the start.
6. **Test placement.** Seed tests and your own inboxes, before and during real sends.

## Copy-paste prompts

### 1. Size and plan

Start here.

```text
Use the inbox-infrastructure-stack skill.
We want to send {{n}} first-touch emails a day. Main domain: {{domain}}. Mailbox provider: {{provider}}. Sending tool: {{tool}}.
Run scripts/inbox_plan.py plan with a per-inbox cap of {{cap, default 30}}, write plan.csv and the warmup ramp, and list every record I need to create. Ask up to 5 questions if something is unclear.
```

### 2. Write the DNS records

After you chose domains.

```text
Use the inbox-infrastructure-stack skill.
Domains: {{list}}. Provider: {{provider}}. Write the exact MX, SPF, DKIM and DMARC records for each domain in the format my registrar needs. Start DMARC at p=none with a reporting address, and tell me when to move to quarantine.
```

### 3. Check and report

After DNS changes, and monthly.

```text
Use the inbox-infrastructure-stack skill.
Run scripts/inbox_plan.py check on {{domains.txt}} with the DKIM selectors {{selectors}}. Show anything that is not a pass, explain why in one line, and give the exact fix.
```

## Scoring rubric

**Setup check (every domain)**

| Check | Pass |
|---|---|
| MX resolves to the mailbox provider | 100% |
| Exactly one SPF record, ending in ~all or -all, under 10 lookups | 100% |
| DKIM key found for the selector in use | 100% |
| DMARC exists with a reporting address | 100% |
| Domain redirects to the main website over HTTPS | 100% |
| Placement test run before the first real send | Yes |
| Cold volume per inbox stays at or under the plan cap | 100% |

## Templates

**Warmup ramp (example, adjust to your provider's guidance)**

```text
Week 1: warmup only, no cold sends
Week 2: up to 10 cold sends per inbox per day
Week 3: up to 20 cold sends per inbox per day
Week 4 on: up to 30 cold sends per inbox per day, if bounce and spam rates are healthy
```

Pause the ramp, do not push through, if bounces or complaints rise (see deliverability-monitor).

## Scripts

Python 3, standard library only. No installs. Run them yourself or let your agent run them.

`inbox_plan.py` has two commands.

```bash
python3 scripts/inbox_plan.py plan --daily-sends 200 --per-inbox-cap 30 --inboxes-per-domain 3 --spare-pct 20 > plan.csv
python3 scripts/inbox_plan.py check domains.txt --selectors google,selector1,selector2 > dns_report.csv
python3 scripts/inbox_plan.py check --from-json dns_answers.json > dns_report.csv
```

`check` queries a public DNS-over-HTTPS resolver, so it needs internet access. `--from-json` reads saved answers, which is how the example output was made.

## Example files

Invented data that shows the format of each input and output.

- `examples/example-plan.csv`: Output of `plan`.
- `examples/example-dns_answers.json`: Saved DNS answers for three domains.
- `examples/example-dns_report.csv`: Output of `check --from-json`.
- `examples/example-notes.md`: What to read from the output.

## Troubleshooting and tips

- **SPF says too many lookups.** Each include, a, mx and redirect counts. Flatten or drop includes you no longer use. The limit is 10.
- **Two SPF records on one domain.** Merge them into one. Two records make SPF fail.
- **DKIM fails in the check.** You probably have a different selector. Look at the provider's setup page for the selector name.
- **Main domain looks tempting for cold mail.** Keep it out. Reputation damage on your main domain also hits invoices, replies and sales mail.
- **Warmup tool promises instant results.** Treat warmup as a slow ramp plus real conversation. There is no switch that gives reputation on day one.

## Files in this folder

- `SKILL.md`: the skill file your agent follows
- `prompts.md`: the prompts above, on their own
- `examples/`: example inputs and outputs
- `scripts/`: `inbox_plan.py`
