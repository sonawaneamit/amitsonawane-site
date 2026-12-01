---
title: "Attribution Ledger: prompts"
slug: "attribution-ledger-prompts"
theme: "GTM engineering"
type: "prompts"
---

# Attribution Ledger: copy-paste prompts

Load SKILL.md into your agent first (see README.md). Replace every `{{placeholder}}` before you send.

## 1. Write the rules

Start here.

```text
Use the attribution-ledger skill.
Our motions: {{outbound, inbound, partners, events}}. Typical sales cycle: {{days}}. Write a one-page rules document: what counts as a touch, the lookback window, what makes an opportunity meeting-sourced, how multiple touches on one day are handled, and what we do with opportunities that have no tracked touch.
```

## 2. Stitch and report

With exports.

```text
Use the attribution-ledger skill.
Touches: {{attach}}. Opportunities: {{attach}}. Run scripts/ledger.py stitch and report with a lookback of {{days}} days. Show the three attribution views side by side and the cost per opportunity by campaign. List opportunities with no tracked touch and say what share of pipeline that is.
```

## 3. Challenge the numbers

Before a review.

```text
Use the attribution-ledger skill.
Here is report.csv: {{attach}}. Tell me which numbers I should not present because the sample is small, which campaigns look good on one rule and bad on another, and what extra data would settle it.
```
