---
title: "Waterfall Enrichment Router: prompts"
slug: "waterfall-enrichment-router-prompts"
theme: "GTM engineering"
type: "prompts"
---

# Waterfall Enrichment Router: copy-paste prompts

Load SKILL.md into your agent first (see README.md). Replace every `{{placeholder}}` before you send.

## 1. Design the waterfall

Start here.

```text
Use the waterfall-enrichment-router skill.
Fields I need: {{fields}}. Providers I can use: {{providers with price per lookup}}. Records are {{contacts or accounts}} with these identifiers: {{domain, name, profile link}}.
Write providers.json, propose a 200-record sample plan, and define the confidence rule for each field. Ask up to 5 questions if something is unclear.
```

## 2. Analyse the sample

After the sample ran.

```text
Use the waterfall-enrichment-router skill.
Here is the attempt log: {{attach attempts.csv}}.
Run scripts/waterfall.py analyze, show cost per hit by provider and field, recommend an order.json, and flag any provider with a good hit rate but low average confidence.
```

## 3. Route a batch

Production runs.

```text
Use the waterfall-enrichment-router skill with order.json.
Enrich {{file}} using the waterfall. Stop at the first value with confidence at or above {{threshold}}. Write the attempt log and resolved.csv, and list records that need manual review. Do not guess values.
```
