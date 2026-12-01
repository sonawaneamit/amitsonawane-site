---
title: "Website Visitor De-anonymizer: prompts"
slug: "website-visitor-deanonymizer-prompts"
theme: "GTM engineering"
type: "prompts"
---

# Website Visitor De-anonymizer: copy-paste prompts

Load SKILL.md into your agent first (see README.md). Replace every `{{placeholder}}` before you send.

## 1. Plan it

Start here.

```text
Use the website-visitor-deanonymizer skill.
Our site is {{url}}. Regions we get traffic from: {{regions}}. Reverse-IP source options: {{what you have}}. Pages that signal buying intent: {{pages}}.
Write a plan with the legal checks for those regions, the data to collect, the matching steps, the page weights and the alert rule. List what I must decide with a lawyer or privacy lead.
```

## 2. Match a batch

To test.

```text
Use the website-visitor-deanonymizer skill.
Here are visits: {{attach}}, an IP map: {{attach}} and our accounts: {{attach}}. Run scripts/visitor_match.py match with the default page weights, show which companies would alert, and list the matches you would not trust and why.
```

## 3. Write the alert

When matching works.

```text
Use the website-visitor-deanonymizer skill.
Write the Slack alert for {{channel}}: company, owner, tier, sessions in the last 7 days, pages in order, intent score and match confidence. Add a button or link to the CRM record. Do not include any individual's name or personal details.
```
