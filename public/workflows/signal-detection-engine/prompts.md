---
title: "Signal Detection Engine: prompts"
slug: "signal-detection-engine-prompts"
theme: "GTM engineering"
type: "prompts"
---

# Signal Detection Engine: copy-paste prompts

Load SKILL.md into your agent first (see README.md). Replace every `{{placeholder}}` before you send.

## 1. Design my signals

Start here.

```text
Use the signal-detection-engine skill.
We sell {{product}} to {{buyer role}} at {{account type}}. Our best deals started when: {{describe 3 to 5 real examples}}.
Sources I can use: {{tools and feeds you have}}.
Propose 5 to 8 signal types with a source, a weight and a half-life for each, and write weights.json. Ask up to 5 questions if something is unclear.
```

## 2. Build the capture

After weights.json is approved.

```text
Use the signal-detection-engine skill with weights.json.
Build the event capture for {{stack: for example Cloudflare Workers, n8n, Zapier, a Python script}}. Write to {{events table or sheet}}. Include the idempotency key, signature check for webhooks, and a retry path. Show me a test event going through.
```

## 3. Score and review

Weekly.

```text
Use the signal-detection-engine skill.
Here is events.csv for the last 90 days: {{attach}}. Run scripts/signal_score.py with weights.json weights, show the top 20 accounts and the reasons, and list any signal type that fired more than 10 times without a single reply or meeting.
```
