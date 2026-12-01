---
title: "Inbound Lead Router: prompts"
slug: "inbound-lead-router-prompts"
theme: "GTM engineering"
type: "prompts"
---

# Inbound Lead Router: copy-paste prompts

Load SKILL.md into your agent first (see README.md). Replace every `{{placeholder}}` before you send.

## 1. Design the routing

Start here.

```text
Use the inbound-lead-router skill.
Owners: {{names and regions}}. Segments: {{segments}}. SLA targets: {{targets by tier}}. Business hours: {{hours and timezone}}.
Write rules.json with ordered territory rules, pools, capacity and the SLA. List the edge cases you need me to decide (existing customer, competitor, free-mail lead, outside territories).
```

## 2. Test on history

Before it goes live.

```text
Use the inbound-lead-router skill with rules.json.
Here are the last {{n}} leads: {{attach}}. Run scripts/route_leads.py route and show assignments per owner, per territory, and every lead that fell through to the default pool. Tell me what looks unfair or wrong.
```

## 3. Weekly SLA report

Every week.

```text
Use the inbound-lead-router skill.
Here are routed leads and first-response times: {{attach}}. Run scripts/route_leads.py sla-check, show met, pending and breached by owner and by tier, and list the three leads with the longest waits and why.
```
