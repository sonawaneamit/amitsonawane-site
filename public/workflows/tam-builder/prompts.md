---
title: "TAM Builder: prompts"
slug: "tam-builder-prompts"
theme: "GTM engineering"
type: "prompts"
---

# TAM Builder: copy-paste prompts

Load SKILL.md into your agent first (see README.md). Replace every `{{placeholder}}` before you send.

## 1. Define seeds and features

Start here.

```text
Use the tam-builder skill.
Our best customers: {{list or attach}}. What they have in common: {{your view}}. Columns in the universe file: {{list}}.
Propose the seed set and the 3 to 5 features to use, and say what you would test before trusting the lookalike score.
```

## 2. Score and count

With the files.

```text
Use the tam-builder skill.
Files: seeds {{attach}}, universe {{attach}}, exclusions {{attach}}, contacts {{attach}}. Run scripts/tam_math.py lookalike, then coverage with a minimum score of {{score}}. Show the funnel by {{segment column}} and the top 50 uncovered accounts.
```

## 3. Plan the build

After the numbers.

```text
Use the tam-builder skill.
Here is coverage.csv: {{attach}}. Recommend which segments to build contacts for first, using coverage, fit and how many accounts are left. State what data is missing to decide the rest. Do not give any numbers that are not in the file.
```
