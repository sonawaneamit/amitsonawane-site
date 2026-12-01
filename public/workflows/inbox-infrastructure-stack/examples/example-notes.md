# Notes (EXAMPLE DATA)

- plan: 200 sends a day at a cap of 30 needs 7 inboxes, plus 2 spares, across 3 domains.
- try-brand passes everything. get-brand has two SPF records, no DMARC and no DKIM. brand-hq has no MX, no SPF and no DKIM, and its DMARC has no reporting address, so it only warns.
- The domains and answers are made up. Run `check` on your own domains for real results.
