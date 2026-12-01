---
title: "Waterfall Enrichment Router"
slug: "waterfall-enrichment-router"
theme: "GTM engineering"
theme_slug: "gtm-engineering"
theme_order: 7
order: 21
summary: "Fill missing emails, phones, titles and company facts by trying data providers in order, stopping at the first answer you trust, tracking cost per hit for each provider, and attaching a confidence score to every value."
---

# Waterfall Enrichment Router

Fill missing emails, phones, titles and company facts by trying data providers in order, stopping at the first answer you trust, tracking cost per hit for each provider, and attaching a confidence score to every value.

| | |
|---|---|
| Theme | GTM engineering |
| Time | 1 day for the router, then a monthly look at provider order |
| Works with | Any agent that can write code or configure an enrichment tool. Accounts with at least one paid or free provider. A CRM or warehouse. |
| You get | A provider order per field, a cost-per-hit table, a confidence score on every enriched value and a review queue for what no provider could fill |

## When to use it

- You pay for one data provider and a large share of rows still come back empty.
- You use several providers but call them all for every row, or in a random order.
- Nobody can say what a good email costs you, or how much to trust a value.

## What you get

- `providers.json`: each provider, the fields it fills, price per lookup and how it reports confidence.
- `order.json`: the call order per field, based on your own cost per hit.
- An enrichment log with one row per attempt: record, field, provider, found, cost, confidence.
- `resolved.csv`: one accepted value per field with its provider, confidence and cost, or a review flag.

## Inputs

| Input | Example | Needed |
|---|---|---|
| Records to enrich | Contacts or accounts with a domain, name or profile link | Yes |
| Fields you need | Work email, direct phone, title, headcount, tech stack | Yes |
| Providers you can use | Two to five, with price per lookup or per credit | Yes |
| Minimum confidence | The lowest score you accept per field | Yes |

## How to run it

1. Load `SKILL.md` into your agent (paste it, attach it, or save it in your agent's skills folder).
2. Paste prompt 1 below with your placeholders filled in.
3. Answer the agent's questions, then review each output file before you act on it.

What the agent does:

1. **List providers.** What each fills, what it costs, how it scores confidence.
2. **Sample.** Run every provider on the same 200 records and log each attempt.
3. **Compute cost per hit.** Total spend divided by accepted values, per provider and field.
4. **Set the order.** Cheapest good source first, expensive sources last.
5. **Route.** Call in order, stop at the first value above the confidence line.
6. **Review.** Re-sample monthly, because provider quality drifts.

## Copy-paste prompts

### 1. Design the waterfall

Start here.

```text
Use the waterfall-enrichment-router skill.
Fields I need: {{fields}}. Providers I can use: {{providers with price per lookup}}. Records are {{contacts or accounts}} with these identifiers: {{domain, name, profile link}}.
Write providers.json, propose a 200-record sample plan, and define the confidence rule for each field. Ask up to 5 questions if something is unclear.
```

### 2. Analyse the sample

After the sample ran.

```text
Use the waterfall-enrichment-router skill.
Here is the attempt log: {{attach attempts.csv}}.
Run scripts/waterfall.py analyze, show cost per hit by provider and field, recommend an order.json, and flag any provider with a good hit rate but low average confidence.
```

### 3. Route a batch

Production runs.

```text
Use the waterfall-enrichment-router skill with order.json.
Enrich {{file}} using the waterfall. Stop at the first value with confidence at or above {{threshold}}. Write the attempt log and resolved.csv, and list records that need manual review. Do not guess values.
```

## Scoring rubric

**Router quality check (sample 50 resolved rows)**

| Check | Pass |
|---|---|
| Every value has a provider, a confidence score and a date | 100% |
| Spot-checked emails pass a mailbox verification step | Per your bounce target |
| Providers are called in cost-per-hit order for each field | Yes |
| No provider is called after an accepted value | 100% |
| Rows with no accepted value land in review, not in a campaign | 100% |
| Cost per accepted value is reported per field every month | Yes |

## Templates

**order.json**

```json
{"email": ["provider_a", "provider_b", "provider_c"],
 "phone": ["provider_b", "provider_c"],
 "title": ["provider_a", "provider_c"]}
```

Order is per field, because the cheapest source for emails is rarely the cheapest for phones.

## Scripts

Python 3, standard library only. No installs. Run them yourself or let your agent run them.

`waterfall.py` has two commands. Both print CSV to stdout.

```bash
python3 scripts/waterfall.py analyze attempts.csv > cost_per_hit.csv
python3 scripts/waterfall.py resolve results.csv order.json --min-confidence 0.7 > resolved.csv
```

`analyze` reads the sample log. `resolve` reads one row per provider answer and applies the order and the confidence line.

## Example files

Invented data that shows the format of each input and output.

- `examples/example-attempts.csv`: A sample log of provider attempts.
- `examples/example-cost_per_hit.csv`: Output of `analyze`.
- `examples/example-results.csv`: Provider answers for four records.
- `examples/example-order.json`: The order used.
- `examples/example-resolved.csv`: Output of `resolve`.
- `examples/example-notes.md`: What to read from the output.

## Troubleshooting and tips

- **A provider has a high hit rate and many bounces.** Hit rate is not accuracy. Verify a sample of its values and lower its confidence score or move it down.
- **Costs differ by unit.** Convert every provider to cost per lookup in one currency before you compare. Credits that refund misses should count only on hits.
- **Order looks wrong after a month.** Providers change coverage. Re-run the 200-record sample and rerun analyze.
- **Two providers disagree.** Keep the value with higher confidence, store the other as an alternate, and flag rows where both are high but different.
- **Do not cache forever.** Add an `enriched_at` date and re-enrich emails and titles after about 90 days, because people change jobs.

## Files in this folder

- `SKILL.md`: the skill file your agent follows
- `prompts.md`: the prompts above, on their own
- `examples/`: example inputs and outputs
- `scripts/`: `waterfall.py`
