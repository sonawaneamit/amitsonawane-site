---
title: "Inbox Infrastructure Stack: prompts"
slug: "inbox-infrastructure-stack-prompts"
theme: "GTM engineering"
type: "prompts"
---

# Inbox Infrastructure Stack: copy-paste prompts

Load SKILL.md into your agent first (see README.md). Replace every `{{placeholder}}` before you send.

## 1. Size and plan

Start here.

```text
Use the inbox-infrastructure-stack skill.
We want to send {{n}} first-touch emails a day. Main domain: {{domain}}. Mailbox provider: {{provider}}. Sending tool: {{tool}}.
Run scripts/inbox_plan.py plan with a per-inbox cap of {{cap, default 30}}, write plan.csv and the warmup ramp, and list every record I need to create. Ask up to 5 questions if something is unclear.
```

## 2. Write the DNS records

After you chose domains.

```text
Use the inbox-infrastructure-stack skill.
Domains: {{list}}. Provider: {{provider}}. Write the exact MX, SPF, DKIM and DMARC records for each domain in the format my registrar needs. Start DMARC at p=none with a reporting address, and tell me when to move to quarantine.
```

## 3. Check and report

After DNS changes, and monthly.

```text
Use the inbox-infrastructure-stack skill.
Run scripts/inbox_plan.py check on {{domains.txt}} with the DKIM selectors {{selectors}}. Show anything that is not a pass, explain why in one line, and give the exact fix.
```
