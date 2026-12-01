---
title: "Deliverability Monitor: prompts"
slug: "deliverability-monitor-prompts"
theme: "GTM engineering"
type: "prompts"
---

# Deliverability Monitor: copy-paste prompts

Load SKILL.md into your agent first (see README.md). Replace every `{{placeholder}}` before you send.

## 1. Set up the monitor

Start here.

```text
Use the deliverability-monitor skill.
Our sending tool: {{tool}}. We send from {{n}} inboxes on {{n}} domains. Write thresholds.json with warn and pause lines for bounce and complaint rates, a minimum send count and a rolling window of {{days}} days. Explain each line in one sentence and tell me where the complaint numbers come from in our setup.
```

## 2. Run the daily check

Every day.

```text
Use the deliverability-monitor skill.
Here is the send export for the last {{days}} days: {{attach}}. Run scripts/deliverability_check.py check, list inboxes to pause, post a short alert to {{channel}} and write dashboard.md. Do not resume anything.
```

## 3. Diagnose a pause

After a pause.

```text
Use the deliverability-monitor skill.
Inbox {{inbox}} was paused for {{reason}}. Here are its sends for the last 14 days: {{attach}}. Check the list source, the share of new contacts, the message and the ramp. Give the three most likely causes with evidence, and a restart plan at a lower volume.
```
