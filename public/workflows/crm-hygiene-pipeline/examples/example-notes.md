# Notes (EXAMPLE DATA)

- dedupe: c2 is the same email as c1 and loses on activity. c4 and c3 share a domain and a name but not an email, so the match is marked for review and is not an automatic merge. The role mailbox info@ is skipped.
- match: c1, c2, c3, c4 and c7 match by domain, and c6 matches by subdomain (mail.bluefin... under bluefin). c5 uses free mail, so it matches by company name instead and gets medium confidence. c8 stays unmatched and goes to the manual queue.
- decay, with the run date fixed at 2026-01-15: c8 is dead, c4 and c5 are stale, the rest are fresh.
