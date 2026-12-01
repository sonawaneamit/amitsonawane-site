# Notes (EXAMPLE DATA)

- L2 arrives at 16:50 with a 60-minute SLA. Only 10 business minutes remain that day, so it is due at 09:50 the next morning.
- L3 arrives at 22:15, after hours, so its 15 minutes start at 09:00 the next working day. It was answered at 09:10 and counts as met.
- L7 would be bo's turn in the rotation, but bo is away on 13 January, so it goes to ana.
- L4 is a country no territory covers, so it goes to the default pool. With `--now 2026-01-15T12:00` it is shown as breached.
- Names, countries and times are made up.
