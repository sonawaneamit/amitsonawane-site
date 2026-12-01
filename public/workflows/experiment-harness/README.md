---
title: "Experiment Harness"
slug: "experiment-harness"
theme: "GTM engineering"
theme_slug: "gtm-engineering"
theme_order: 7
order: 34
summary: "Run fair tests on outreach and lifecycle programs: assign people to A/B cohorts and a holdout in a way that cannot be gamed, size the test before you start, check the split is healthy, and call a winner only when the statistics support it."
---

# Experiment Harness

Run fair tests on outreach and lifecycle programs: assign people to A/B cohorts and a holdout in a way that cannot be gamed, size the test before you start, check the split is healthy, and call a winner only when the statistics support it.

| | |
|---|---|
| Theme | GTM engineering |
| Time | 1 day to set up, then each test follows the same checklist |
| Works with | Any agent that can export a list and write results back. Python 3 for assignment, sample size and analysis. A sending tool or CRM that can take a cohort column. |
| You get | A pre-registered test plan, deterministic cohort assignment with a holdout, a sample size calculation, a split-health check and a plain-language readout with confidence intervals |

## When to use it

- You change subject lines, sequences or offers and cannot tell if it worked.
- Results are called after two days because one arm looks ahead.
- You want to know what your whole outbound program adds, not only which email variant wins.

## What you get

- `plan.md`: hypothesis, metric, sample size, run length and stop rule, written before the test starts.
- `assignments.csv`: each person in a cohort, assigned by a repeatable hash.
- `readout.txt`: rates, differences, confidence intervals, p-values and a split-health check.
- A decision log with the call and the date.

## Inputs

| Input | Example | Needed |
|---|---|---|
| Population | The list you will test on, with a stable id per person or account | Yes |
| Hypothesis | One change and one primary metric | Yes |
| Baseline rate | Your current reply or meeting rate | Yes |
| Smallest effect worth acting on | For example 2 points on reply rate | Yes |

## How to run it

1. Load `SKILL.md` into your agent (paste it, attach it, or save it in your agent's skills folder).
2. Paste prompt 1 below with your placeholders filled in.
3. Answer the agent's questions, then review each output file before you act on it.

What the agent does:

1. **Write the plan.** Hypothesis, one primary metric, minimum effect, stop rule.
2. **Size it.** How many people per arm you need.
3. **Assign.** Deterministic hash with an experiment salt, plus a holdout.
4. **Run.** Do not peek and stop early. Do not change the test.
5. **Check the split.** Counts per arm must match the plan.
6. **Analyse and decide.** Difference, interval, p-value, then ship, iterate or stop.

## Copy-paste prompts

### 1. Plan a test

Start here.

```text
Use the experiment-harness skill.
We want to test {{one change}} on {{population}}. Primary metric: {{metric}}. Current rate: {{baseline}}. Smallest improvement worth acting on: {{effect}}. Available people: {{n}}.
Run scripts/experiment.py size, write plan.md with the stop rule, and tell me honestly if I do not have enough people to detect that effect.
```

### 2. Assign cohorts

After the plan is approved.

```text
Use the experiment-harness skill with plan.md.
Assign {{ids file}} with scripts/experiment.py assign using experiment name {{name}}, variants {{control,b}} and a holdout of {{pct}} percent. Write assignments.csv and show the counts per group.
```

### 3. Read out

At the planned end date only.

```text
Use the experiment-harness skill.
Results: {{attach results.csv}}. Run scripts/experiment.py analyze with the expected split {{control=45,b=45,holdout=10}}. Report the split-health check first. Then rates, differences with intervals and p-values. Give a ship, iterate or stop call and say what we still do not know.
```

## Scoring rubric

**Test quality check**

| Check | Pass |
|---|---|
| Hypothesis and primary metric are written before the test starts | 100% |
| Sample size supports the smallest effect worth acting on | Yes |
| Assignment is by hash, not by hand or by rep choice | 100% |
| Split-health check passes before any result is read | Yes |
| The test ran to its planned end | Yes |
| One primary metric, other metrics marked as exploratory | Yes |
| A holdout exists for program-level questions | Yes |

## Templates

**plan.md (example)**

```text
Hypothesis: Subject line B will raise reply rate over subject line A.
Primary metric: replies per delivered first email, within 7 days.
Baseline: {{baseline}}. Smallest effect worth acting on: {{effect}}.
Sample size per arm: {{from the size command}}.
Split: control 45, B 45, holdout 10 (no outreach).
Run: until all sends are delivered plus 7 days. No peeking decisions.
Decision rule: ship B if the 95 percent interval for the difference is above zero and the effect is at least the minimum. Otherwise keep A.
```

## Scripts

Python 3, standard library only. No installs. Run them yourself or let your agent run them.

`experiment.py` has three commands.

```bash
python3 scripts/experiment.py size --baseline 0.05 --mde 0.02 > size.txt
python3 scripts/experiment.py assign ids.csv --experiment subject-test-1 --variants control,b --holdout-pct 10 > assignments.csv
python3 scripts/experiment.py analyze results.csv --expect control=45,b=45,holdout=10 > readout.txt
```

`ids.csv` needs an `id` column. `results.csv` columns: `id, group, converted` (1 or 0). `size` gives the people needed per arm for a two-sided 5 percent test with 80 percent power; change them with `--alpha` and `--power`.

## Example files

Invented data that shows the format of each input and output.

- `examples/example-ids.csv`: Twenty made-up ids.
- `examples/example-assignments.csv`: Output of `assign`.
- `examples/example-size.txt`: Output of `size`.
- `examples/example-results.csv`: Made-up results for 600 people.
- `examples/example-readout.txt`: Output of `analyze`.
- `examples/example-notes.md`: What to read from the output.

## Troubleshooting and tips

- **The test is too small.** Either test a bigger change, widen the population, or lengthen the run. A small test cannot find a small effect, whatever the p-value looks like.
- **The split check fails.** Do not read the results. Find the cause: a filter that removed more people from one arm, a tool that sent unevenly, or a bug in assignment.
- **Someone peeked and stopped early.** Early stops inflate false wins. Write the end date in the plan and keep to it, or use a method built for sequential tests.
- **Ten metrics, one winner.** Pick one primary metric. Treat the rest as exploratory and expect some to look good by chance.
- **A holdout feels wasteful.** It is the only way to know what the program adds. Keep it small, like 5 to 10 percent, and keep it clean.

## Files in this folder

- `SKILL.md`: the skill file your agent follows
- `prompts.md`: the prompts above, on their own
- `examples/`: example inputs and outputs
- `scripts/`: `experiment.py`
