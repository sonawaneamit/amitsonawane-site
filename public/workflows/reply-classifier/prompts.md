---
title: "Reply Classifier: prompts"
slug: "reply-classifier-prompts"
theme: "GTM engineering"
type: "prompts"
---

# Reply Classifier: copy-paste prompts

Load SKILL.md into your agent first (see README.md). Replace every `{{placeholder}}` before you send.

## 1. Define labels and routes

Start here.

```text
Use the reply-classifier skill.
Here are 50 real replies to our outreach: {{attach}}. Propose a label set of no more than 8, with a one-line definition and one route per label (Slack channel, CRM action, or suppression). Mark which labels must be handled within an hour.
```

## 2. Build and test

After labels are agreed.

```text
Use the reply-classifier skill.
Here are 100 labelled replies: {{attach}}. Run scripts/classify_replies.py eval. Show accuracy, precision and recall by label and 10 examples it got wrong. Propose rule changes first, then a model prompt for what is left.
```

## 3. Run on new replies

Daily.

```text
Use the reply-classifier skill.
Classify the replies in {{file}} as of {{today}}. For out-of-office replies give the return date. Write classified.csv, post interested and referral replies to {{channel}}, suppress opt-outs and bounces, and list every reply under 0.7 confidence for me to review. Do not send any reply.
```
