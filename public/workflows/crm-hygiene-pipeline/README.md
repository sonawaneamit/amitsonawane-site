---
title: "CRM Hygiene Pipeline"
slug: "crm-hygiene-pipeline"
theme: "GTM engineering"
theme_slug: "gtm-engineering"
theme_order: 7
order: 24
summary: "Keep the CRM trustworthy by merging duplicates with clear survivor rules, matching every lead to the right account, and decaying records that nobody has verified or touched, on a schedule, with a log of every change."
---

# CRM Hygiene Pipeline

Keep the CRM trustworthy by merging duplicates with clear survivor rules, matching every lead to the right account, and decaying records that nobody has verified or touched, on a schedule, with a log of every change.

| | |
|---|---|
| Theme | GTM engineering |
| Time | 1 day for the first clean, then a scheduled weekly run |
| Works with | Any agent that can read a CRM export or call a CRM API. Python 3 for the checks. A sandbox or backup before bulk changes. |
| You get | A deduped contact file with survivor and reason, leads matched to accounts with a method and confidence, a freshness status per record and a change log |

## When to use it

- Reps find three records for one person and do not know which is right.
- Leads arrive with no account, so routing and reporting break.
- The database has not been cleaned in a year and half the emails bounce.

## What you get

- `contacts_deduped.csv`: every row with `dup_of` and `dup_reason`.
- `contacts_matched.csv`: account id, match method and confidence per lead.
- `contacts_status.csv`: fresh, stale or dead, with the next action.
- A change log you can use to undo a merge.

## Inputs

| Input | Example | Needed |
|---|---|---|
| Contacts export | Name, email, company, title, owner, last activity date | Yes |
| Accounts export | Account id, name, domain, owner | Yes |
| Survivor rules | Which record wins in a merge, and which fields to keep | Yes |
| Decay windows | Days before a record is stale and dead | Yes |

## How to run it

1. Load `SKILL.md` into your agent (paste it, attach it, or save it in your agent's skills folder).
2. Paste prompt 1 below with your placeholders filled in.
3. Answer the agent's questions, then review each output file before you act on it.

What the agent does:

1. **Back up.** Export everything before any bulk change.
2. **Dedupe.** Exact email first, then fuzzy name within the same domain.
3. **Match to accounts.** Email domain first, company name second, manual queue last.
4. **Decay.** Mark records stale and dead from last verified and last activity dates.
5. **Apply in batches.** Small batch, check, then the rest. Log every change.
6. **Schedule.** Run weekly and report the share of clean records.

## Copy-paste prompts

### 1. Audit my CRM

Start here.

```text
Use the crm-hygiene-pipeline skill.
Here is a contacts export: {{attach}} and an accounts export: {{attach}}. Run the checks without changing anything. Report duplicate rate, share of contacts with no account, share stale and dead, and 10 examples of each problem. Ask me the survivor rules before you propose merges.
```

### 2. Propose fixes

After the audit.

```text
Use the crm-hygiene-pipeline skill.
Survivor rules: {{rules}}. Decay windows: {{stale days}} and {{dead days}}. Produce the dedupe, match and decay outputs and a change log. Mark any merge with a name match but different email domain as needs review. Do not apply anything.
```

### 3. Apply a batch

After I approve.

```text
Use the crm-hygiene-pipeline skill.
Apply the approved changes in {{CRM}} in batches of {{n}}. After each batch, read back 10 records and show me before and after. Stop on any error. Write every change to the log with the old values.
```

## Scoring rubric

**Hygiene check (sample 50 rows after a run)**

| Check | Pass |
|---|---|
| Merged pairs are really the same person | 100% |
| Merge keeps the most recent activity and all owner history | 100% |
| Leads matched by domain land on the right account | 98%+ |
| Free-mail addresses are not matched to accounts by domain | 100% |
| Every change is in the log with old values | 100% |
| Records marked dead are archived, not deleted, until the retention date | Yes |

## Templates

**Survivor rules (example)**

```text
1. Keep the record with the most recent activity date.
2. If tied, keep the record with the most filled fields.
3. Keep the owner of the record with the most recent activity.
4. Copy any missing field from the other record. Never overwrite a filled field.
5. Keep the older created date.
```

## Scripts

Python 3, standard library only. No installs. Run them yourself or let your agent run them.

`crm_hygiene.py` has three commands. Each prints CSV to stdout and never edits your source file.

```bash
python3 scripts/crm_hygiene.py dedupe contacts.csv > contacts_deduped.csv
python3 scripts/crm_hygiene.py match contacts.csv accounts.csv > contacts_matched.csv
python3 scripts/crm_hygiene.py decay contacts.csv --today 2026-01-15 --stale-days 180 --dead-days 365 > contacts_status.csv
```

Contact columns used: `contact_id, name, email, company, last_activity, last_verified`. Account columns: `account_id, name, domain`.

## Example files

Invented data that shows the format of each input and output.

- `examples/example-contacts.csv`: Eight made-up contacts with duplicates.
- `examples/example-accounts.csv`: Three made-up accounts.
- `examples/example-contacts_deduped.csv`: Output of `dedupe`.
- `examples/example-contacts_matched.csv`: Output of `match`.
- `examples/example-contacts_status.csv`: Output of `decay`.
- `examples/example-notes.md`: What to read from the output.

## Troubleshooting and tips

- **Two people share one email.** Shared inboxes (info@, sales@) are not people. Keep them as role contacts and skip them in dedupe.
- **Same name at a big company.** Fuzzy name match inside one domain can merge two real people. Send those to review.
- **Account match is wrong for subsidiaries.** Add a parent account field and a domain alias table. Match to the child where you can.
- **Reps hate bulk merges.** Show 20 before-and-after examples first, and publish the survivor rules.
- **Never hard-delete first.** Archive for 30 to 90 days. Deleting is the step you cannot undo.

## Files in this folder

- `SKILL.md`: the skill file your agent follows
- `prompts.md`: the prompts above, on their own
- `examples/`: example inputs and outputs
- `scripts/`: `crm_hygiene.py`
