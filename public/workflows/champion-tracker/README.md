---
title: "Champion Tracker"
slug: "champion-tracker"
theme: "GTM engineering"
theme_slug: "gtm-engineering"
theme_order: 7
order: 30
summary: "Keep track of the people who used, bought or loved your product, notice when they move to a new company, rank the move by how well the new company fits, map warm introductions, and trigger a timely, human re-engagement."
---

# Champion Tracker

Keep track of the people who used, bought or loved your product, notice when they move to a new company, rank the move by how well the new company fits, map warm introductions, and trigger a timely, human re-engagement.

| | |
|---|---|
| Theme | GTM engineering |
| Time | 1 day to set up, then a weekly or monthly run |
| Works with | Any agent that can read a CRM export and a job-change data source you are licensed to use. Python 3 for the move detection. |
| You get | A champion list with last known company, a move report with a trigger and priority per person, warm-intro candidates and a re-engagement playbook |

## When to use it

- Your best users leave for other companies and you never hear about it.
- You have past customers and champions in the CRM and nobody looks at them.
- You want warm introductions into new accounts, not cold sends.

## What you get

- `champions.csv`: people with real positive history, with their last known company and title.
- `moves.csv`: who moved, to where, the trigger, the priority and the date to act.
- Warm-intro candidates: people on your side who already know the new company.
- A re-engagement playbook with message principles and a stop rule.

## Inputs

| Input | Example | Needed |
|---|---|---|
| Champion list | Past users, buyers and advocates with relationship notes | Yes |
| Job-change data | A licensed provider, alerts, or periodic profile checks you do within site terms | Yes |
| Target accounts | Your ICP tiers, so you know when a move lands somewhere good | Yes |
| Relationship data | Customers, advisors, investors and team members who know people | Optional |

## How to run it

1. Load `SKILL.md` into your agent (paste it, attach it, or save it in your agent's skills folder).
2. Paste prompt 1 below with your placeholders filled in.
3. Answer the agent's questions, then review each output file before you act on it.

What the agent does:

1. **Define champions.** Only people with a real positive history.
2. **Track moves.** Compare last known company with current company on a schedule.
3. **Classify.** New target account, other company, same company with a new role.
4. **Find the path.** Who on your side knows someone at the new company?
5. **Re-engage.** A short, personal message after a sensible wait.
6. **Log.** Record outcome so the next move is better.

## Copy-paste prompts

### 1. Build the champion list

Start here.

```text
Use the champion-tracker skill.
Here is a CRM export of won deals and active users: {{attach}}. Pick people who were champions, with the reason each qualifies (renewed, expanded, referred, gave a testimonial). Leave out anyone who churned unhappy or asked not to be contacted. Write champions.csv.
```

### 2. Find moves

On a schedule.

```text
Use the champion-tracker skill.
Here are champions: {{attach}}, current job data: {{attach}}, and our target accounts: {{attach}}. Run scripts/champion_moves.py moves with a wait of {{n}} days and the connections file. List every move with trigger, priority, source link and the suggested action. Do not send anything.
```

### 3. Draft the reach-out

For one person.

```text
Use the champion-tracker skill.
Draft a short note to {{name}}, who used {{product}} at {{old company}} and is now {{role}} at {{new company}}. Reference one specific thing we did together. Congratulate, ask nothing big, offer one useful thing, and make it easy to ignore. Under 80 words. I will review before it goes anywhere.
```

## Scoring rubric

**Tracker quality check (sample 20 moves)**

| Check | Pass |
|---|---|
| Every move has a dated, linked source | 100% |
| The person really is a champion with a positive history | 100% |
| Opted-out people never appear in the action list | 100% |
| Priority matches the new company's ICP tier | Yes |
| A warm path is listed where one exists | Yes |
| Each reach-out is personal, short and reviewed by a person | 100% |

## Templates

**champions.csv**

```text
person_id,name,last_known_company,last_known_title,relationship,why_champion,last_checked
p1,Ana Ruiz,northwind.example.com,Operations Lead,champion,renewed twice and referred a peer,2025-11-01
```

## Scripts

Python 3, standard library only. No installs. Run them yourself or let your agent run them.

`champion_moves.py` has one command that prints CSV to stdout.

```bash
python3 scripts/champion_moves.py moves champions.csv current.csv targets.csv --connections connections.csv --wait-days 30 > moves.csv
```

`current.csv` columns: `person_id, current_company, current_title, observed_date, source_url`. `targets.csv`: `domain, tier`. `connections.csv` (optional): `connector, company_domain, strength` (1 to 3).

## Example files

Invented data that shows the format of each input and output.

- `examples/example-champions.csv`: Four made-up champions.
- `examples/example-current.csv`: Their current companies.
- `examples/example-targets.csv`: Target accounts with tiers.
- `examples/example-connections.csv`: People on your side with a company.
- `examples/example-moves.csv`: Output of `moves`.
- `examples/example-notes.md`: What to read from the output.

## Troubleshooting and tips

- **Too many false moves.** Normalise company domains first. A rebrand or subsidiary can look like a move.
- **Messages feel creepy.** Never mention that you track people. Congratulate on the new role from a public post and keep the reason for writing honest.
- **The champion left unhappy.** Do not contact. Record the reason and remove them from the list.
- **Reply rate is low.** Wait a month or two after the start date, send fewer and more personal messages, and test the timing (experiment-harness).
- **No warm path exists.** A short direct note from the person who worked with them still beats a cold sequence.

## Files in this folder

- `SKILL.md`: the skill file your agent follows
- `prompts.md`: the prompts above, on their own
- `examples/`: example inputs and outputs
- `scripts/`: `champion_moves.py`
