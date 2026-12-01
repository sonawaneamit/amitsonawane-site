---
title: "Website Visitor De-anonymizer"
slug: "website-visitor-deanonymizer"
theme: "GTM engineering"
theme_slug: "gtm-engineering"
theme_order: 7
order: 27
summary: "Match anonymous website visits to companies with a reverse IP lookup, filter out internet providers and VPNs, score the pages they read, match the company to your account list, and alert the owner in real time when a target account is in buying mode."
---

# Website Visitor De-anonymizer

Match anonymous website visits to companies with a reverse IP lookup, filter out internet providers and VPNs, score the pages they read, match the company to your account list, and alert the owner in real time when a target account is in buying mode.

| | |
|---|---|
| Theme | GTM engineering |
| Time | 1 to 2 days, plus a legal review of your region's rules |
| Works with | Any agent that can read web analytics or server logs. A reverse-IP data source you are licensed to use. Slack and a CRM. |
| You get | A visit-to-company matching pipeline with confidence, a page-intent score, an alert rule and a privacy checklist |

## When to use it

- You get web traffic and have no idea which companies it is.
- A target account reads your pricing page and nobody on the team knows until later.
- You want sales alerts based on behaviour, not only form fills.

## What you get

- `ip_map.csv` or an API connection that maps IP ranges to companies, with a type and a confidence.
- `account_alerts.csv`: company, sessions, intent score, pages, owner, alert yes or no.
- A Slack alert format with the page trail and the owner.
- A privacy note: legal basis, retention, opt-out.

## Inputs

| Input | Example | Needed |
|---|---|---|
| Visit data | Timestamp, IP, page, session id from analytics or server logs | Yes |
| Reverse-IP source | A licensed provider or your own mapping of known ranges | Yes |
| Account list | Your target accounts with owner and tier | Yes |
| Page weights | Which pages signal buying intent | Yes |

## How to run it

1. Load `SKILL.md` into your agent (paste it, attach it, or save it in your agent's skills folder).
2. Paste prompt 1 below with your placeholders filled in.
3. Answer the agent's questions, then review each output file before you act on it.

What the agent does:

1. **Check the rules.** Decide the legal basis and consent flow for your regions first.
2. **Collect visits.** IP, time, page and session, nothing more than you need.
3. **Look up companies.** Longest-prefix match on IP ranges, with a confidence value.
4. **Filter noise.** Drop internet providers, cloud hosts, VPNs and your own team.
5. **Score.** Weight pages by intent and add up per company in a time window.
6. **Alert.** Real-time message to the account owner when a target crosses the line.

## Copy-paste prompts

### 1. Plan it

Start here.

```text
Use the website-visitor-deanonymizer skill.
Our site is {{url}}. Regions we get traffic from: {{regions}}. Reverse-IP source options: {{what you have}}. Pages that signal buying intent: {{pages}}.
Write a plan with the legal checks for those regions, the data to collect, the matching steps, the page weights and the alert rule. List what I must decide with a lawyer or privacy lead.
```

### 2. Match a batch

To test.

```text
Use the website-visitor-deanonymizer skill.
Here are visits: {{attach}}, an IP map: {{attach}} and our accounts: {{attach}}. Run scripts/visitor_match.py match with the default page weights, show which companies would alert, and list the matches you would not trust and why.
```

### 3. Write the alert

When matching works.

```text
Use the website-visitor-deanonymizer skill.
Write the Slack alert for {{channel}}: company, owner, tier, sessions in the last 7 days, pages in order, intent score and match confidence. Add a button or link to the CRM record. Do not include any individual's name or personal details.
```

## Scoring rubric

**Matching quality check (sample 30 alerts)**

| Check | Pass |
|---|---|
| Matched company is plausible for the visit (pages, region, size) | 90%+ |
| ISP, cloud and VPN ranges are excluded | 100% |
| Your own staff and known partners are excluded | 100% |
| Alerts go only to accounts on the target list | 100% |
| Match confidence is shown in every alert | 100% |
| Legal basis and retention are written down for each region | Yes |

## Templates

**Page weights (example)**

```json
{"/pricing": 25, "/demo": 30, "/security": 15, "/customers": 10, "/integrations": 8, "/blog": 2}
```

Weights are a starting guess. Compare alerts with later meetings and adjust, as in the signal-detection-engine workflow.

## Scripts

Python 3, standard library only. No installs. Run them yourself or let your agent run them.

`visitor_match.py` has one command that prints CSV to stdout.

```bash
python3 scripts/visitor_match.py match visits.csv ip_map.csv accounts.csv --threshold 30 > account_alerts.csv
```

`visits.csv` columns: `visit_id, ts, ip, page, session_id`. `ip_map.csv`: `cidr, company_domain, type, confidence` where type is `business`, `isp`, `cloud` or `vpn`. `accounts.csv`: `domain, owner, tier`. The example uses reserved documentation IP ranges.

## Example files

Invented data that shows the format of each input and output.

- `examples/example-visits.csv`: Nine made-up visits.
- `examples/example-ip_map.csv`: A made-up IP map using documentation ranges.
- `examples/example-accounts.csv`: Target accounts.
- `examples/example-account_alerts.csv`: Output of `match`.
- `examples/example-notes.md`: What to read from the output.

## Troubleshooting and tips

- **Most traffic maps to nothing.** That is normal. Many visits come from homes, mobile networks and VPNs. Expect partial coverage and never claim full identification.
- **A big company has many offices.** One range can cover thousands of people. Treat the match as the company, never as one person.
- **Alerts are noisy.** Raise the threshold, require two sessions, or require a high-intent page like pricing.
- **Region has strict consent rules.** Do the legal work first. In some regions this needs consent or a documented balancing test. Ask your privacy lead.
- **Sales over-reads the alert.** Tell reps what it is: a company looked at these pages. It is a reason to research, not a reason to claim you were tracking them.

## Files in this folder

- `SKILL.md`: the skill file your agent follows
- `prompts.md`: the prompts above, on their own
- `examples/`: example inputs and outputs
- `scripts/`: `visitor_match.py`
