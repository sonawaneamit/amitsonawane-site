---
title: "ICP Scoring Model"
slug: "icp-scoring-model"
theme: "GTM engineering"
theme_slug: "gtm-engineering"
theme_order: 7
order: 23
summary: "Score every account on firmographic fit and technology fit with weights you can read, then backtest the score against your closed-won and closed-lost deals so the weights come from evidence and not opinion."
---

# ICP Scoring Model

Score every account on firmographic fit and technology fit with weights you can read, then backtest the score against your closed-won and closed-lost deals so the weights come from evidence and not opinion.

| | |
|---|---|
| Theme | GTM engineering |
| Time | Half a day for a first model, then a quarterly re-backtest |
| Works with | Any agent that can read a CSV export from your CRM. Python 3 for the backtest. Closed-won and closed-lost history helps a lot. |
| You get | A scoring file with weights, a score for every account, a backtest table showing win rate by tier, and a list of rules that do not earn their points |

## When to use it

- Your ICP is a paragraph in a deck, and nobody can turn it into a number.
- Reps and marketing disagree on what a good account looks like.
- You have won and lost deals and have never checked which traits predicted them.

## What you get

- `icp.json`: rules with points, grouped as firmographic and technographic fit.
- `accounts_scored.csv`: score and tier for every account.
- `backtest.csv`: win rate and count per tier, and per-rule lift.
- A short note on which rules to keep, change or drop.

## Inputs

| Input | Example | Needed |
|---|---|---|
| Accounts with traits | Industry, headcount, region, revenue band, tools in use | Yes |
| Deal outcomes | Won or lost, with a close date, for as many deals as you have | Yes (for the backtest) |
| Your current ICP | The paragraph you use today | Yes |
| Technology data | Tools or platforms the account uses, from an enrichment source | Optional |

## How to run it

1. Load `SKILL.md` into your agent (paste it, attach it, or save it in your agent's skills folder).
2. Paste prompt 1 below with your placeholders filled in.
3. Answer the agent's questions, then review each output file before you act on it.

What the agent does:

1. **Write the hypothesis.** Turn the ICP paragraph into traits you can measure.
2. **Pick features.** Firmographic and technographic columns you actually have.
3. **Set starting weights.** Rough points that add to 100.
4. **Backtest.** Score past deals blind to the outcome and compare win rates by tier.
5. **Adjust.** Move points toward rules with lift, remove rules with none.
6. **Ship and recheck.** Write the score to the CRM and rerun the backtest each quarter.

## Copy-paste prompts

### 1. Turn my ICP into rules

Start here.

```text
Use the icp-scoring-model skill.
Our ICP today: {{paste the paragraph}}. Columns I have for accounts: {{list}}. Write icp.json with firmographic and technographic rules and points that add to 100. Say which traits I cannot measure with the data I have.
```

### 2. Backtest

With closed deals.

```text
Use the icp-scoring-model skill.
Here are accounts with outcomes: {{attach}}. Run scripts/icp_backtest.py with icp.json. Show win rate by tier, lift per rule, and the sample size behind each number. Tell me which conclusions are too thin to trust.
```

### 3. Rewrite the weights

After the backtest.

```text
Use the icp-scoring-model skill.
Here is backtest.csv: {{attach}}. Propose a new icp.json. Change only rules whose lift is supported by at least {{n}} deals. Show old and new weights side by side and what would change in tier counts.
```

## Scoring rubric

**Model quality check**

| Check | Pass |
|---|---|
| Points add to 100 and every rule is readable in plain words | Yes |
| Backtest uses deals the weights were not tuned on, or states the risk of overfitting | Yes |
| Win rate rises from tier C to tier A | Yes |
| Every number is shown with its deal count | 100% |
| Rules with no lift are removed or reduced | Yes |
| Score and tier written to the CRM with the model version | Yes |

## Templates

**icp.json**

```json
{"version": "2026-01",
 "rules": [
  {"name": "size_fit", "column": "employees", "op": "between", "value": [20, 500], "points": 25},
  {"name": "industry_fit", "column": "industry", "op": "in", "value": ["accounting", "legal"], "points": 25},
  {"name": "region_fit", "column": "country", "op": "in", "value": ["US", "CA", "GB"], "points": 10},
  {"name": "uses_crm", "column": "tools", "op": "contains_any", "value": ["hubspot", "salesforce"], "points": 20},
  {"name": "hiring_ops", "column": "signal", "op": "not_empty", "points": 20}
 ],
 "tiers": {"A": 70, "B": 40}}
```

Operators: `between`, `in`, `contains_any`, `not_empty`, `equals`. Same format as the lead-sourcing-enrichment skill.

## Scripts

Python 3, standard library only. No installs. Run them yourself or let your agent run them.

`icp_backtest.py` scores accounts and, when a `won` column is present, prints a backtest.

```bash
python3 scripts/icp_backtest.py score accounts.csv icp.json > accounts_scored.csv
python3 scripts/icp_backtest.py backtest accounts.csv icp.json > backtest.csv
```

`accounts.csv` needs a `won` column (1 for won, 0 for lost) for the backtest. Rows with an empty `won` are skipped.

## Example files

Invented data that shows the format of each input and output.

- `examples/example-accounts.csv`: Twelve made-up accounts with outcomes.
- `examples/example-icp.json`: The rules used.
- `examples/example-accounts_scored.csv`: Output of `score`.
- `examples/example-backtest.csv`: Output of `backtest`.
- `examples/example-notes.md`: What to read from the output.

## Troubleshooting and tips

- **Tier A wins no more often than tier C.** The model is not predicting. Check data quality first, then try different features.
- **Too few deals.** Under about 50 closed deals, treat the backtest as a hint only. Use customer interviews and the best 10 accounts to set weights.
- **Overfitting.** Tune on older deals and test on the newest quarter. Do not keep adding rules until the backtest looks perfect.
- **A rule has lift but you cannot get the data at scale.** Keep it for manual review, not for automatic scoring.
- **Closed-lost deals are missing.** Won-only data cannot tell you what differentiates. Add lost and no-decision deals, or compare with accounts that never converted.

## Files in this folder

- `SKILL.md`: the skill file your agent follows
- `prompts.md`: the prompts above, on their own
- `examples/`: example inputs and outputs
- `scripts/`: `icp_backtest.py`
