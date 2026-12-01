---
title: "TAM Builder"
slug: "tam-builder"
theme: "GTM engineering"
theme_slug: "gtm-engineering"
theme_order: 7
order: 29
summary: "Size and build your addressable market from the ground up: start from your best customers, find lookalikes in a company universe, remove accounts you should never contact, and measure how much of the market you actually have contacts for."
---

# TAM Builder

Size and build your addressable market from the ground up: start from your best customers, find lookalikes in a company universe, remove accounts you should never contact, and measure how much of the market you actually have contacts for.

| | |
|---|---|
| Theme | GTM engineering |
| Time | 1 to 2 days for a first pass, then a quarterly refresh |
| Works with | Any agent that can read CSV exports. A company universe from a data provider or public sources. Your customer list and exclusion lists. |
| You get | A seed profile, a lookalike score for every company in the universe, exclusion lists applied, a TAM to SAM to covered funnel by segment and a prioritised build list |

## When to use it

- Your market size is a number from a slide, not from a list of real companies.
- You prospect from a pile of lists and cannot say what share of the market you cover.
- You keep contacting customers, competitors or people who asked you to stop.

## What you get

- `seeds.csv`: your best customers and why they are best.
- `universe_scored.csv`: every company with a lookalike score.
- `exclusions.csv`: customers, competitors, do-not-contact and partners.
- `coverage.csv`: TAM, addressable, in-fit and covered counts by segment.

## Inputs

| Input | Example | Needed |
|---|---|---|
| Seed customers | 10 to 50 of your best accounts, with a reason each | Yes |
| Company universe | A broad list with industry, size, region and domain | Yes |
| Exclusion lists | Customers, competitors, partners, do-not-contact, past opt-outs | Yes |
| Contact coverage | Which accounts already have a verified contact | Yes |

## How to run it

1. Load `SKILL.md` into your agent (paste it, attach it, or save it in your agent's skills folder).
2. Paste prompt 1 below with your placeholders filled in.
3. Answer the agent's questions, then review each output file before you act on it.

What the agent does:

1. **Pick seeds.** Your best customers, not all customers.
2. **Choose features.** Industry, size, region and anything else that separates seeds from the rest.
3. **Score lookalikes.** Rank the universe by similarity to the seeds.
4. **Apply exclusions.** Remove anyone you must not contact before counting.
5. **Do the coverage math.** TAM, addressable, in-fit, covered, by segment.
6. **Build the list.** Enrich and contact the high-fit, uncovered accounts first.

## Copy-paste prompts

### 1. Define seeds and features

Start here.

```text
Use the tam-builder skill.
Our best customers: {{list or attach}}. What they have in common: {{your view}}. Columns in the universe file: {{list}}.
Propose the seed set and the 3 to 5 features to use, and say what you would test before trusting the lookalike score.
```

### 2. Score and count

With the files.

```text
Use the tam-builder skill.
Files: seeds {{attach}}, universe {{attach}}, exclusions {{attach}}, contacts {{attach}}. Run scripts/tam_math.py lookalike, then coverage with a minimum score of {{score}}. Show the funnel by {{segment column}} and the top 50 uncovered accounts.
```

### 3. Plan the build

After the numbers.

```text
Use the tam-builder skill.
Here is coverage.csv: {{attach}}. Recommend which segments to build contacts for first, using coverage, fit and how many accounts are left. State what data is missing to decide the rest. Do not give any numbers that are not in the file.
```

## Scoring rubric

**Market list check (sample 30 accounts)**

| Check | Pass |
|---|---|
| Top-scored accounts look like your best customers to someone who knows them | 90%+ |
| No customer, competitor or opt-out appears in the build list | 100% |
| TAM, addressable and covered counts reconcile line by line | Yes |
| Every segment shows its count, not only a percent | 100% |
| The universe source and date are written down | Yes |
| Score is rechecked against closed-won (icp-scoring-model) each quarter | Yes |

## Templates

**exclusions.csv**

```text
domain,reason
northwind.example.com,customer
rivalco.example.net,competitor
partner.example.org,partner
optout.example.com,do_not_contact
```

## Scripts

Python 3, standard library only. No installs. Run them yourself or let your agent run them.

`tam_math.py` has two commands. Both print CSV to stdout.

```bash
python3 scripts/tam_math.py lookalike seeds.csv universe.csv --features industry,country,employees > universe_scored.csv
python3 scripts/tam_math.py coverage universe_scored.csv exclusions.csv contacts.csv --min-score 0.6 --segment country > coverage.csv
```

All files need a `domain` column. Features named in `--features` must exist in the seed and universe files. A numeric feature is scored by closeness on a log scale; any other feature by the share of seeds with the same value.

## Example files

Invented data that shows the format of each input and output.

- `examples/example-seeds.csv`: Four made-up best customers.
- `examples/example-universe.csv`: Eight made-up companies.
- `examples/example-exclusions.csv`: Two exclusions.
- `examples/example-contacts.csv`: Accounts that already have a contact.
- `examples/example-universe_scored.csv`: Output of `lookalike`.
- `examples/example-coverage.csv`: Output of `coverage`.
- `examples/example-notes.md`: What to read from the output.

## Troubleshooting and tips

- **Lookalikes all look the same.** Your seeds may be too similar. Add a feature that separates good customers from poor ones, such as retention or expansion.
- **TAM is huge and unusable.** That is TAM. Work from addressable and in-fit counts. Report all three.
- **The universe is stale.** Write the source and date next to the number, and refresh each quarter.
- **Excluding competitors removes real buyers.** Keep the reason code. Some 'competitors' are partners or customers in other lines. Review the list yearly.
- **Coverage is low everywhere.** Start with the segment that has the most in-fit accounts and the fewest contacts, then run the waterfall-enrichment-router on it.

## Files in this folder

- `SKILL.md`: the skill file your agent follows
- `prompts.md`: the prompts above, on their own
- `examples/`: example inputs and outputs
- `scripts/`: `tam_math.py`
