---
title: "Reply Classifier"
slug: "reply-classifier"
theme: "GTM engineering"
theme_slug: "gtm-engineering"
theme_order: 7
order: 26
summary: "Read every reply to your outreach, tag the intent, pull the return date out of out-of-office messages, and route each reply to the right place in Slack and the CRM, with a human check on anything the classifier is unsure about."
---

# Reply Classifier

Read every reply to your outreach, tag the intent, pull the return date out of out-of-office messages, and route each reply to the right place in Slack and the CRM, with a human check on anything the classifier is unsure about.

| | |
|---|---|
| Theme | GTM engineering |
| Time | Half a day for the rules baseline, one more day if you add a model |
| Works with | Any agent that can read replies from your sending tool or inbox. Slack or another chat tool. Python 3 for the baseline classifier and the evaluation. |
| You get | A label set with routing rules, a baseline classifier, return-date parsing for out-of-office replies, a labelled test set with accuracy numbers and a Slack routing map |

## When to use it

- Replies pile up in a shared inbox and hot ones are found late.
- Out-of-office and bounce messages are mixed with real replies.
- Opt-outs are handled by hand and sometimes missed.

## What you get

- `labels.md`: the intents, what each means and where it goes.
- `classified.csv`: label, confidence, return date and route per reply.
- A labelled test set and an accuracy report by label.
- A Slack routing map with one channel or owner per route.

## Inputs

| Input | Example | Needed |
|---|---|---|
| Replies | Subject, body, sender and received date from your sending tool | Yes |
| Label set | Interested, referral, not interested, opt-out, out of office, bounce, wrong person | Yes |
| 100 labelled replies | Labelled by a person from your own data | Yes (for testing) |
| Routing targets | Slack channels, CRM fields, owners | Yes |

## How to run it

1. Load `SKILL.md` into your agent (paste it, attach it, or save it in your agent's skills folder).
2. Paste prompt 1 below with your placeholders filled in.
3. Answer the agent's questions, then review each output file before you act on it.

What the agent does:

1. **Define labels.** Few, distinct and each tied to one action.
2. **Label a test set.** 100 or more real replies, labelled by a person.
3. **Baseline.** Rules for the clear cases, including opt-out and out-of-office.
4. **Add a model.** Use a language model for the rest, with the labels and examples in the prompt.
5. **Parse dates.** Out-of-office replies get a return date and a snooze.
6. **Route and review.** Send to Slack and the CRM, and send low confidence to a human.

## Copy-paste prompts

### 1. Define labels and routes

Start here.

```text
Use the reply-classifier skill.
Here are 50 real replies to our outreach: {{attach}}. Propose a label set of no more than 8, with a one-line definition and one route per label (Slack channel, CRM action, or suppression). Mark which labels must be handled within an hour.
```

### 2. Build and test

After labels are agreed.

```text
Use the reply-classifier skill.
Here are 100 labelled replies: {{attach}}. Run scripts/classify_replies.py eval. Show accuracy, precision and recall by label and 10 examples it got wrong. Propose rule changes first, then a model prompt for what is left.
```

### 3. Run on new replies

Daily.

```text
Use the reply-classifier skill.
Classify the replies in {{file}} as of {{today}}. For out-of-office replies give the return date. Write classified.csv, post interested and referral replies to {{channel}}, suppress opt-outs and bounces, and list every reply under 0.7 confidence for me to review. Do not send any reply.
```

## Scoring rubric

**Classifier check (on a held-out labelled set)**

| Check | Pass |
|---|---|
| Opt-out replies are caught | 100% recall |
| Interested replies reach a human quickly | Recall high enough that no hot reply waits |
| Out-of-office return dates are correct | 95%+ on replies that state a date |
| Bounces are separated from replies | Yes |
| Low-confidence replies go to a human | 100% |
| The test set is refreshed from new replies each quarter | Yes |

## Templates

**Routing map (example)**

```text
interested        -> #gtm-hot-replies, owner notified, task due today
referral          -> #gtm-referrals, add the new contact, thank the sender
not_interested    -> close the sequence, tag the reason if given
opt_out           -> suppress everywhere now, confirm, no more messages
out_of_office     -> snooze the sequence until the return date
bounce            -> mark email invalid, pause that inbox if many (deliverability-monitor)
wrong_person      -> ask for the right contact, fix the CRM record
unknown           -> #gtm-review for a person
```

## Scripts

Python 3, standard library only. No installs. Run them yourself or let your agent run them.

`classify_replies.py` has two commands. It is a rules baseline: use it to catch the clear cases and to measure anything you add.

```bash
python3 scripts/classify_replies.py classify replies.csv --today 2026-01-15 > classified.csv
python3 scripts/classify_replies.py eval labelled.csv --today 2026-01-15 > report.txt
```

`replies.csv` columns: `reply_id, subject, body`. `labelled.csv` adds `true_label`.

## Example files

Invented data that shows the format of each input and output.

- `examples/example-replies.csv`: Eight made-up replies with true labels.
- `examples/example-classified.csv`: Output of `classify`.
- `examples/example-report.txt`: Output of `eval`.
- `examples/example-notes.md`: What to read from the output.

## Troubleshooting and tips

- **The classifier labels out-of-office as interested.** Check auto-reply patterns first. Auto-replies often contain words like 'contact me'. The script tests for them before intent.
- **A date has no year.** Assume the next occurrence after the received date. The script does this.
- **People say no politely.** Add real phrases from your data to the rules, and watch low-confidence cases in review.
- **Opt-out misses.** Treat any 'remove me', 'stop' or 'unsubscribe' as an opt-out, even inside a longer message. Missing one is worse than a false alarm.
- **Accuracy looks great but misses hot replies.** Report recall for interested replies on its own. Overall accuracy hides the labels that matter.

## Files in this folder

- `SKILL.md`: the skill file your agent follows
- `prompts.md`: the prompts above, on their own
- `examples/`: example inputs and outputs
- `scripts/`: `classify_replies.py`
