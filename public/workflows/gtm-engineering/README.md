---
title: "GTM Engineering"
slug: "gtm-engineering"
theme: "GTM engineering"
theme_slug: "gtm-engineering"
theme_order: 7
summary: "Fifteen workflows that chain into one go-to-market system: detect signals, enrich, decide who to target, route, reach out, classify replies, and learn from the numbers."
---

# GTM Engineering

Fifteen workflows that chain into one go-to-market system. Each one is a skill file an AI agent can follow, with copy-paste prompts, a working script and example data. They are generic: to adapt the system to a company, start from that company's ICP, its sales motion and the data it already has, then build the stages in the order below.

GTM engineering is the work of building the systems around go-to-market tools: which signals matter, how much to trust a data value, when a send should stop, how to tell a real win from noise. The tools change. The judgment about how to wire them together is the part that lasts.

## The system in one picture

```text
 1 DETECT        2 ENRICH            3 DECIDE WHO       4 ROUTE         5 REACH                 6 CLASSIFY       7 LEARN
 signals         waterfall           ICP score          inbound lead    inbox infrastructure    reply            attribution
 champions   ->  CRM hygiene     ->  TAM            ->  router      ->  multi-channel       ->  classifier   ->  ledger
 site visitors   research agent                                         deliverability monitor                   experiment harness
```

Every stage reads from and writes to the same four tables, so the stages snap together:

| Table | What it holds | Written by | Read by |
|---|---|---|---|
| `accounts` | One row per company: domain, fit score, tier, owner | TAM builder, ICP scoring model, CRM hygiene | Everything |
| `contacts` | One row per person: role, verified email, status, source | Waterfall router, champion tracker, CRM hygiene | Orchestrator, router |
| `events` | One row per thing that happened: signal, touch, reply, meeting | Signals, visitors, orchestrator, reply classifier | Attribution, experiments, scoring |
| `opportunities` | One row per deal: account, created, amount, first meeting | CRM | Attribution, ICP backtest |

## The seven stages

### 1. Detect
Find out who is worth talking to now, and why.
- **[Signal Detection Engine](signal-detection-engine/README.md)**: job changes, funding and hiring events into one log, scored with decay.
- **[Champion Tracker](champion-tracker/README.md)**: past users and buyers who moved to a new company, with warm paths.
- **[Website Visitor De-anonymizer](website-visitor-deanonymizer/README.md)**: which target companies read your site, at company level only.

### 2. Enrich
Turn a name and a domain into a record you can use, and keep it true.
- **[Waterfall Enrichment Router](waterfall-enrichment-router/README.md)**: providers in cost-per-hit order, with a confidence score on every value.
- **[CRM Hygiene Pipeline](crm-hygiene-pipeline/README.md)**: dedupe, lead-to-account matching and stale-record decay.
- **[Research Agent](research-agent/README.md)**: briefs where every claim has a quote and a checked source.

### 3. Decide who
Say who you are for, with numbers.
- **[ICP Scoring Model](icp-scoring-model/README.md)**: readable weights, backtested on closed-won and closed-lost.
- **[TAM Builder](tam-builder/README.md)**: lookalikes, exclusions and coverage math on a real company list.

### 4. Route
Get each inbound lead to the right person, fast.
- **[Inbound Lead Router](inbound-lead-router/README.md)**: territory rules, round-robin with capacity and an SLA clock.

### 5. Reach
Send without burning your reputation, one conversation per person.
- **[Inbox Infrastructure Stack](inbox-infrastructure-stack/README.md)**: domains, SPF, DKIM, DMARC, warmup and placement tests.
- **[Multi-Channel Orchestrator](multi-channel-orchestrator/README.md)**: email, LinkedIn and call tasks with suppression across channels.
- **[Deliverability Monitor](deliverability-monitor/README.md)**: bounce and complaint alerts, auto-pause and a domain health dashboard.

### 6. Classify
Read every reply in minutes, not days.
- **[Reply Classifier](reply-classifier/README.md)**: intent tags, out-of-office dates and Slack routing, with a person checking the unsure ones.

### 7. Learn
Find out what actually worked.
- **[Attribution Ledger](attribution-ledger/README.md)**: one touch ledger, three credit views and cost per opportunity.
- **[Experiment Harness](experiment-harness/README.md)**: A/B cohorts, a holdout and honest statistics.

## Suggested build order

You do not need all fifteen at once. A sensible order:

1. **Foundation:** CRM hygiene, ICP scoring model, TAM builder. Everything else is only as good as the account and contact data.
2. **Sending safely:** Inbox infrastructure stack, then the deliverability monitor before the first real send.
3. **Find and enrich:** Waterfall router, signal detection engine, research agent.
4. **Run it:** Multi-channel orchestrator, reply classifier, inbound lead router.
5. **Measure:** Attribution ledger and experiment harness from week one of sending, so results are comparable.
6. **Extend:** Champion tracker and the website visitor de-anonymizer once the basics hold.

## How to use a skill file

Every workflow folder has a `SKILL.md`. It tells the agent what to do, step by step, with inputs, data model, tool options, success metrics and guardrails.

1. **Any chat assistant.** Attach `SKILL.md` or paste it as your first message. Then paste prompt 1 from the folder's `prompts.md` with the placeholders filled in.
2. **Agents with a skills folder.** Copy the workflow folder into the agent's skills directory so the path ends in `<slug>/SKILL.md`, then ask: "Use the <slug> skill for {{your case}}".
3. **Coding agents.** Put the folder in your project and point the agent at it: "Follow ./gtm-engineering/<slug>/SKILL.md".

Scripts in `scripts/` need only Python 3 (standard library). Everything in `examples/` is invented data that shows the format.

## Shared guardrails

- Business contacts only, for a business purpose, with a lawful basis and an easy opt-out. Honour opt-outs everywhere, immediately.
- Use data only within its licence and each platform's terms. No login bypass, no scraping private data.
- A person approves anything that goes out under your name. Agents draft, label and route.
- Show counts next to rates. Keep sources and dates next to numbers.
- Do not present a score as a fact or an association as a cause.

## Folder layout

```text
gtm-engineering/
  README.md            this file
  manifest.json        machine-readable index
  <slug>/
    README.md          the human page: when to use, what you get, how to run, prompts, rubric, tips
    SKILL.md           the skill file for the agent
    prompts.md         copy-paste prompts on their own
    scripts/           a small Python 3 tool
    examples/          invented example inputs and outputs
```
