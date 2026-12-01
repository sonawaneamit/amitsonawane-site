---
title: "ICP Scoring Model: prompts"
slug: "icp-scoring-model-prompts"
theme: "GTM engineering"
type: "prompts"
---

# ICP Scoring Model: copy-paste prompts

Load SKILL.md into your agent first (see README.md). Replace every `{{placeholder}}` before you send.

## 1. Turn my ICP into rules

Start here.

```text
Use the icp-scoring-model skill.
Our ICP today: {{paste the paragraph}}. Columns I have for accounts: {{list}}. Write icp.json with firmographic and technographic rules and points that add to 100. Say which traits I cannot measure with the data I have.
```

## 2. Backtest

With closed deals.

```text
Use the icp-scoring-model skill.
Here are accounts with outcomes: {{attach}}. Run scripts/icp_backtest.py with icp.json. Show win rate by tier, lift per rule, and the sample size behind each number. Tell me which conclusions are too thin to trust.
```

## 3. Rewrite the weights

After the backtest.

```text
Use the icp-scoring-model skill.
Here is backtest.csv: {{attach}}. Propose a new icp.json. Change only rules whose lift is supported by at least {{n}} deals. Show old and new weights side by side and what would change in tier counts.
```
