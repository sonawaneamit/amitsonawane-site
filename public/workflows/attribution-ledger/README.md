---
title: "Attribution Ledger"
slug: "attribution-ledger"
theme: "GTM engineering"
theme_slug: "gtm-engineering"
theme_order: 7
order: 33
summary: "Keep one ledger of every touch, stitch the touches to accounts and opportunities, credit pipeline to the touch that led to the first meeting, and report cost per opportunity by campaign, with the rules written down so nobody argues about the numbers."
---

# Attribution Ledger

Keep one ledger of every touch, stitch the touches to accounts and opportunities, credit pipeline to the touch that led to the first meeting, and report cost per opportunity by campaign, with the rules written down so nobody argues about the numbers.

| | |
|---|---|
| Theme | GTM engineering |
| Time | 1 to 2 days for the ledger and report, then a monthly review |
| Works with | Any agent that can read exports from your sending tools, ad platforms, CRM and scheduler. Python 3 for the stitching. A warehouse or spreadsheet. |
| You get | One touch table, a stitched opportunity table, three attribution views side by side, and cost per opportunity by campaign |

## When to use it

- Marketing and sales claim the same pipeline and nobody can show the touches.
- You cannot say what an opportunity costs by channel or campaign.
- Reports change when someone changes a filter.

## What you get

- `touches.csv`: one row per touch with account, channel, campaign, date and cost.
- `stitched.csv`: per opportunity, the touch path and the credited campaign under each rule.
- `report.csv`: per campaign, opportunities under each rule, pipeline and cost per opportunity.
- A short attribution rules page the team signs off.

## Inputs

| Input | Example | Needed |
|---|---|---|
| Touches | Emails, calls, LinkedIn tasks, ads, events, webinars, with account and cost | Yes |
| Opportunities | Account, created date, amount, first meeting date, stage | Yes |
| Cost data | Cost per touch, or spend per campaign | Yes |
| Rules | Lookback window and what counts as meeting-sourced | Yes |

## How to run it

1. Load `SKILL.md` into your agent (paste it, attach it, or save it in your agent's skills folder).
2. Paste prompt 1 below with your placeholders filled in.
3. Answer the agent's questions, then review each output file before you act on it.

What the agent does:

1. **Write the rules.** Lookback window, what a touch is, what counts as meeting-sourced.
2. **Collect touches.** Every channel writes to the ledger with an account id.
3. **Stitch.** Join touches to opportunities by account and date.
4. **Credit.** First touch, last touch and meeting-sourced, side by side.
5. **Cost it.** Divide cost by opportunities, per campaign.
6. **Review.** Monthly, with sales, and change rules only in writing.

## Copy-paste prompts

### 1. Write the rules

Start here.

```text
Use the attribution-ledger skill.
Our motions: {{outbound, inbound, partners, events}}. Typical sales cycle: {{days}}. Write a one-page rules document: what counts as a touch, the lookback window, what makes an opportunity meeting-sourced, how multiple touches on one day are handled, and what we do with opportunities that have no tracked touch.
```

### 2. Stitch and report

With exports.

```text
Use the attribution-ledger skill.
Touches: {{attach}}. Opportunities: {{attach}}. Run scripts/ledger.py stitch and report with a lookback of {{days}} days. Show the three attribution views side by side and the cost per opportunity by campaign. List opportunities with no tracked touch and say what share of pipeline that is.
```

### 3. Challenge the numbers

Before a review.

```text
Use the attribution-ledger skill.
Here is report.csv: {{attach}}. Tell me which numbers I should not present because the sample is small, which campaigns look good on one rule and bad on another, and what extra data would settle it.
```

## Scoring rubric

**Ledger quality check (sample 20 opportunities)**

| Check | Pass |
|---|---|
| Every touch has an account, a date, a channel and a campaign | 100% |
| Duplicates are removed by touch id | 100% |
| Credited touch for each opportunity can be traced to a ledger row | 100% |
| Three views are shown together, not only the flattering one | Yes |
| Opportunities with no tracked touch are reported, not hidden | Yes |
| Rules change only with a dated note | Yes |

## Templates

**Attribution rules (example)**

```text
Touch: any outbound email, call, LinkedIn task, ad click, event scan or webinar attendance logged against an account.
Lookback: 90 days before the opportunity's created date.
First touch: the earliest touch in the lookback.
Last touch: the latest touch before the opportunity was created.
Meeting-sourced: the latest touch on or before the first meeting date, inside the lookback.
No tracked touch: reported as "untracked", never assigned.
```

## Scripts

Python 3, standard library only. No installs. Run them yourself or let your agent run them.

`ledger.py` has two commands. Both print CSV to stdout.

```bash
python3 scripts/ledger.py stitch touches.csv opps.csv --lookback 90 > stitched.csv
python3 scripts/ledger.py report touches.csv opps.csv --lookback 90 > report.csv
```

`touches.csv` columns: `touch_id, date, account_domain, channel, campaign, cost`. `opps.csv` columns: `opp_id, account_domain, created_date, amount, first_meeting_date`.

## Example files

Invented data that shows the format of each input and output.

- `examples/example-touches.csv`: Made-up touches.
- `examples/example-opps.csv`: Three made-up opportunities.
- `examples/example-stitched.csv`: Output of `stitch`.
- `examples/example-report.csv`: Output of `report`.
- `examples/example-notes.md`: What to read from the output.

## Troubleshooting and tips

- **Everyone disagrees about credit.** Show first touch, last touch and meeting-sourced side by side. Agreement across views is stronger than any single view.
- **No tracked touch for many opportunities.** That is a finding. Inbound, referrals and word of mouth often leave no touch. Report the untracked share.
- **Account ids do not match across tools.** Use the domain as the join key and fix domains in crm-hygiene-pipeline first.
- **Costs are fuzzy.** Start with direct costs (data, tools, ad spend, sender cost). Add people time later, as a separate column.
- **Small numbers.** Do not compare cost per opportunity between campaigns with only one or two opportunities each.

## Files in this folder

- `SKILL.md`: the skill file your agent follows
- `prompts.md`: the prompts above, on their own
- `examples/`: example inputs and outputs
- `scripts/`: `ledger.py`
