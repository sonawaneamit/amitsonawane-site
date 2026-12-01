---
title: "Champion Tracker: prompts"
slug: "champion-tracker-prompts"
theme: "GTM engineering"
type: "prompts"
---

# Champion Tracker: copy-paste prompts

Load SKILL.md into your agent first (see README.md). Replace every `{{placeholder}}` before you send.

## 1. Build the champion list

Start here.

```text
Use the champion-tracker skill.
Here is a CRM export of won deals and active users: {{attach}}. Pick people who were champions, with the reason each qualifies (renewed, expanded, referred, gave a testimonial). Leave out anyone who churned unhappy or asked not to be contacted. Write champions.csv.
```

## 2. Find moves

On a schedule.

```text
Use the champion-tracker skill.
Here are champions: {{attach}}, current job data: {{attach}}, and our target accounts: {{attach}}. Run scripts/champion_moves.py moves with a wait of {{n}} days and the connections file. List every move with trigger, priority, source link and the suggested action. Do not send anything.
```

## 3. Draft the reach-out

For one person.

```text
Use the champion-tracker skill.
Draft a short note to {{name}}, who used {{product}} at {{old company}} and is now {{role}} at {{new company}}. Reference one specific thing we did together. Congratulate, ask nothing big, offer one useful thing, and make it easy to ignore. Under 80 words. I will review before it goes anywhere.
```
