---
title: "Research Agent: prompts"
slug: "research-agent-prompts"
theme: "GTM engineering"
type: "prompts"
---

# Research Agent: copy-paste prompts

Load SKILL.md into your agent first (see README.md). Replace every `{{placeholder}}` before you send.

## 1. Research one account

Start here.

```text
Use the research-agent skill.
Account: {{company}} ({{domain}}). Sources to use: the latest annual report, up to {{n}} podcast or interview transcripts from the last 12 months, and the careers page. Goal: {{goal}}.
Save each source as text with its URL and date. Then write claims.jsonl where every claim has an exact quote and the source file. Do not write the brief yet.
```

## 2. Verify and write

After claims exist.

```text
Use the research-agent skill.
Run scripts/claim_check.py verify claims.jsonl sources/. For every claim that fails, either fix the quote from the source or delete the claim. Then write brief.md using verified claims only, each with a footnote, and put anything you inferred in a separate section called Inferences.
```

## 3. Turn it into one opener

Last step.

```text
Use the research-agent skill with brief.md.
Write 3 possible first lines for an email to {{role}} at {{company}}. Each must rest on exactly one verified claim and name the source. No flattery, no claims about their internal problems, and nothing that is not in the brief.
```
