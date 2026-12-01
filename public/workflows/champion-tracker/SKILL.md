---
name: "champion-tracker"
description: "Build a champion tracker: define champions as past users, buyers and advocates with real positive history, check a licensed job-change source on a schedule, detect moves by comparing last known and current company, classify each move by the new company's ICP tier, map warm introductions from customers, advisors and team members who know the new company, wait a sensible number of days, and send short personal re-engagement notes that a human reviews. Use when good customers change jobs and nobody follows."
---

# Champion tracker

## Goal
Treat people who liked your product as an asset that moves with them. When one lands somewhere that fits, you start with trust, and a warm path if you have one. Part of GTM engineering. Fed by: crm-hygiene-pipeline, icp-scoring-model. Feeds: signal-detection-engine, multi-channel-orchestrator, attribution-ledger.

## When to use
- Customers and users change jobs and nobody notices.
- Won and renewed accounts have contacts the team no longer talks to.
- You want better first touches than cold outreach.

## Inputs
- A champion list from the CRM: who, where they were, why they qualify.
- A job-change source you are licensed to use, or a manual periodic check within the site's terms.
- Target account list with ICP tier.
- Connections: customers, advisors, investors and team members, with where they work.

## Data model
`champions`: `person_id, name, last_known_company, last_known_title, relationship, why_champion, last_checked, do_not_contact`
`current`: `person_id, current_company, current_title, observed_date, source_url`
`moves`: `person_id, from, to, trigger, priority, act_on, source_url, warm_intros`
`outcomes`: `person_id, action, date, result`

## Step 1. Define champions
A champion has real positive history: renewed, expanded, referred, spoke publicly, or gave a clear endorsement. Not everyone who signed. Record why. Remove anyone who left unhappy, asked not to be contacted, or sits on a suppression list.

## Step 2. Track moves
On a schedule (weekly or monthly), compare each champion's last known company with the current one from your source. Use domains, not names, and keep a rebrand and acquisition table to avoid false moves. Save the source link and the date you saw it.

## Step 3. Classify
Run `scripts/champion_moves.py moves champions.csv current.csv targets.csv`.
- `moved_to_target_account`: the new company is on your target list. Priority by tier (A high, B medium).
- `moved_to_other_company`: not on the list. Low priority, still worth a short note if the relationship was strong.
- `same_company_new_role`: a promotion or change. Useful for the existing account.
- `no_change` and `no_data`: nothing to do.
`act_on` is the observed date plus a wait (default 30 days) so the person has time to settle.

## Step 4. Find the warm path
For moves into target accounts, look through connections for people who work at the new company, or who know the champion well. The script lists people at the same company domain, sorted by relationship strength. A short intro request from a person who knows them beats any sequence.

## Step 5. Re-engage
- Wait for `act_on`.
- Write a short personal note: congratulations, one specific memory of working together, one useful thing, no big ask, easy to ignore.
- Use a warm intro where one exists, the champion's own network second, cold email last.
- A human sends it. Stop after one follow-up. If there is no reply, wait for a real trigger.

## Step 6. Log and learn
Record each outreach and result. Review quarterly: how many moves, how many into target accounts, replies, meetings, pipeline. Move the wait time and message to what works (use experiment-harness for fair tests).

## Tool options
Job-change data from a provider or from alerts you set up yourself. A CRM for the champion list and tasks. A spreadsheet or script for move detection. A relationship-mapping or CRM feature for connections. Pick sources whose terms allow this use.

## Output
`moves.csv`: `person_id, name, from_company, to_company, trigger, priority, act_on, source_url, warm_intros`

## Success metrics
- Share of champions tracked with a current company less than 90 days old.
- Moves into target accounts per month.
- Reply and meeting rate on champion notes versus cold outreach to the same accounts.
- Pipeline and wins sourced from champion moves (attribution-ledger).

## Guardrails
- Use only data you are licensed to use and sources that allow it. No scraping behind logins.
- Business context only. Do not track personal life.
- Honour opt-outs and do-not-contact immediately, including across companies.
- Never say or imply you were monitoring the person.
- Keep personal data to name, role and company, with a source and a retention date.
- A person reviews every message.
