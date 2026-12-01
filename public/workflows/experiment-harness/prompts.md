---
title: "Experiment Harness: prompts"
slug: "experiment-harness-prompts"
theme: "GTM engineering"
type: "prompts"
---

# Experiment Harness: copy-paste prompts

Load SKILL.md into your agent first (see README.md). Replace every `{{placeholder}}` before you send.

## 1. Plan a test

Start here.

```text
Use the experiment-harness skill.
We want to test {{one change}} on {{population}}. Primary metric: {{metric}}. Current rate: {{baseline}}. Smallest improvement worth acting on: {{effect}}. Available people: {{n}}.
Run scripts/experiment.py size, write plan.md with the stop rule, and tell me honestly if I do not have enough people to detect that effect.
```

## 2. Assign cohorts

After the plan is approved.

```text
Use the experiment-harness skill with plan.md.
Assign {{ids file}} with scripts/experiment.py assign using experiment name {{name}}, variants {{control,b}} and a holdout of {{pct}} percent. Write assignments.csv and show the counts per group.
```

## 3. Read out

At the planned end date only.

```text
Use the experiment-harness skill.
Results: {{attach results.csv}}. Run scripts/experiment.py analyze with the expected split {{control=45,b=45,holdout=10}}. Report the split-health check first. Then rates, differences with intervals and p-values. Give a ship, iterate or stop call and say what we still do not know.
```
