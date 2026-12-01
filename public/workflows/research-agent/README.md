---
title: "Research Agent"
slug: "research-agent"
theme: "GTM engineering"
theme_slug: "gtm-engineering"
theme_order: 7
order: 28
summary: "Build an account research agent that reads annual reports, podcast transcripts and hiring pages, writes a short brief where every claim carries a source and a quote, and checks each quote against the saved source before anyone reads the brief."
---

# Research Agent

Build an account research agent that reads annual reports, podcast transcripts and hiring pages, writes a short brief where every claim carries a source and a quote, and checks each quote against the saved source before anyone reads the brief.

| | |
|---|---|
| Theme | GTM engineering |
| Time | 1 day for the agent and checker, then minutes per account |
| Works with | Any agent with web access and file access. Python 3 for the claim checker. A place to save source text. |
| You get | A research brief template, a claims file with a quote per claim, a checker that fails unsupported claims, and a guardrail list for the agent's prompt |

## When to use it

- Reps send emails with research they cannot back up.
- An agent writes account briefs that sound right and sometimes contain made-up facts.
- You want personalisation based on what the company actually said, not guesses.

## What you get

- `sources/`: saved text of every page, filing and transcript used, with its URL and date.
- `claims.jsonl`: one line per claim with the quote and source file.
- `claim_report.csv`: verified or failed, with the reason.
- `brief.md`: only verified claims, each footnoted with a source.

## Inputs

| Input | Example | Needed |
|---|---|---|
| Target account | Company name and domain | Yes |
| Source types | Annual report (10-K), podcast or interview transcripts, careers page | Yes |
| What you want to learn | Priorities, initiatives, hiring focus, language they use | Yes |
| Brief use | First-touch opener, call prep, account plan | Yes |

## How to run it

1. Load `SKILL.md` into your agent (paste it, attach it, or save it in your agent's skills folder).
2. Paste prompt 1 below with your placeholders filled in.
3. Answer the agent's questions, then review each output file before you act on it.

What the agent does:

1. **Collect sources.** Fetch and save the text of each source with URL and date.
2. **Extract facts.** Pull claims, each with an exact quote and where it came from.
3. **Verify.** A script checks that every quote is in the saved source and every number matches.
4. **Write the brief.** Use verified claims only. Mark inferences as inferences.
5. **Review.** A person reads the brief and the failed claims.
6. **Log.** Keep sources and claims so the brief can be audited.

## Copy-paste prompts

### 1. Research one account

Start here.

```text
Use the research-agent skill.
Account: {{company}} ({{domain}}). Sources to use: the latest annual report, up to {{n}} podcast or interview transcripts from the last 12 months, and the careers page. Goal: {{goal}}.
Save each source as text with its URL and date. Then write claims.jsonl where every claim has an exact quote and the source file. Do not write the brief yet.
```

### 2. Verify and write

After claims exist.

```text
Use the research-agent skill.
Run scripts/claim_check.py verify claims.jsonl sources/. For every claim that fails, either fix the quote from the source or delete the claim. Then write brief.md using verified claims only, each with a footnote, and put anything you inferred in a separate section called Inferences.
```

### 3. Turn it into one opener

Last step.

```text
Use the research-agent skill with brief.md.
Write 3 possible first lines for an email to {{role}} at {{company}}. Each must rest on exactly one verified claim and name the source. No flattery, no claims about their internal problems, and nothing that is not in the brief.
```

## Scoring rubric

**Brief quality check (sample 5 briefs)**

| Check | Pass |
|---|---|
| Every claim has a quote and a source file | 100% |
| Every quote is found in the saved source | 100% |
| Every number in a claim appears in its quote | 100% |
| Inferences are labelled as inferences | 100% |
| A person could open each source and see the claim in under a minute | Yes |
| Brief contains nothing from outside the sources | 100% |

## Templates

**claims.jsonl (one JSON object per line)**

```json
{"claim_id": "c1", "claim": "Revenue grew 12% year over year", "source_file": "10k.txt", "quote": "net revenue increased 12% compared to the prior year"}
```

`quote` must be copied from the source text. The checker ignores case and extra spaces, nothing else.

## Scripts

Python 3, standard library only. No installs. Run them yourself or let your agent run them.

`claim_check.py` has one command. It prints CSV to stdout and a summary to stderr.

```bash
python3 scripts/claim_check.py verify claims.jsonl sources/ > claim_report.csv
```

Statuses: `verified`, `quote_not_found`, `number_not_in_quote`, `missing_source`, `no_quote`.

## Example files

Invented data that shows the format of each input and output.

- `examples/example-claims.jsonl`: Five made-up claims.
- `examples/sources/example-10k.txt`: A made-up annual report excerpt.
- `examples/sources/example-podcast.txt`: A made-up transcript excerpt.
- `examples/sources/example-careers.txt`: A made-up careers page.
- `examples/example-claim_report.csv`: Output of `verify`.
- `examples/example-notes.md`: What to read from the output.

## Troubleshooting and tips

- **The agent paraphrases quotes.** Tell it to copy exactly. A paraphrase fails the check, which is the point.
- **A source needs a login.** Do not bypass it. Use a public source or ask the owner for an export.
- **Transcripts have errors.** Quote carefully and check the audio for key lines before you rely on them.
- **Pages change.** Save the text and the date when you fetch. Cite the saved copy.
- **An inference is tempting.** Write it in the Inferences section with the evidence. Never put it in the claims list.

## Files in this folder

- `SKILL.md`: the skill file your agent follows
- `prompts.md`: the prompts above, on their own
- `examples/`: example inputs and outputs
- `scripts/`: `claim_check.py`
