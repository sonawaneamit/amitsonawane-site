---
title: "Multi-Channel Orchestrator: prompts"
slug: "multi-channel-orchestrator-prompts"
theme: "GTM engineering"
type: "prompts"
---

# Multi-Channel Orchestrator: copy-paste prompts

Load SKILL.md into your agent first (see README.md). Replace every `{{placeholder}}` before you send.

## 1. Design the sequence

Start here.

```text
Use the multi-channel-orchestrator skill.
Buyer: {{role}}. Offer: {{offer}}. Channels available: {{email, LinkedIn tasks, calls}}. Daily capacity per channel: {{numbers}}.
Write sequence.json with 4 to 6 steps, day offsets and the purpose of each step. Add the suppression rules, and mark every step that needs a human.
```

## 2. Build today's tasks

Every morning.

```text
Use the multi-channel-orchestrator skill with sequence.json.
Prospects: {{attach}}. Events: {{attach}}. Run scripts/orchestrate.py today with today's date. Show the tasks per channel and everyone who is suppressed with the reason. Do not send anything.
```

## 3. Weekly review

Every week.

```text
Use the multi-channel-orchestrator skill.
Here are last week's events: {{attach}}. Show replies and meetings per channel and per step, how many prospects were suppressed and why, and any prospect who got two touches on one day. Suggest one change to the sequence.
```
