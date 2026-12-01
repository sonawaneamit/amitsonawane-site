---
title: "CRM Hygiene Pipeline: prompts"
slug: "crm-hygiene-pipeline-prompts"
theme: "GTM engineering"
type: "prompts"
---

# CRM Hygiene Pipeline: copy-paste prompts

Load SKILL.md into your agent first (see README.md). Replace every `{{placeholder}}` before you send.

## 1. Audit my CRM

Start here.

```text
Use the crm-hygiene-pipeline skill.
Here is a contacts export: {{attach}} and an accounts export: {{attach}}. Run the checks without changing anything. Report duplicate rate, share of contacts with no account, share stale and dead, and 10 examples of each problem. Ask me the survivor rules before you propose merges.
```

## 2. Propose fixes

After the audit.

```text
Use the crm-hygiene-pipeline skill.
Survivor rules: {{rules}}. Decay windows: {{stale days}} and {{dead days}}. Produce the dedupe, match and decay outputs and a change log. Mark any merge with a name match but different email domain as needs review. Do not apply anything.
```

## 3. Apply a batch

After I approve.

```text
Use the crm-hygiene-pipeline skill.
Apply the approved changes in {{CRM}} in batches of {{n}}. After each batch, read back 10 records and show me before and after. Stop on any error. Write every change to the log with the old values.
```
