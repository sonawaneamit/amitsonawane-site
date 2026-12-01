# Notes (EXAMPLE DATA)

- northwind has two sessions over two days. Day one adds blog 2, pricing 25 and security 15, and day two adds pricing again (once per day), for 67, so it alerts the owner.
- 198.51.100.7 maps to an internet provider range, so it is dropped.
- 203.0.113.200 falls in a more specific range with confidence 0.5, below the 0.6 line, so it is dropped even though the wider range matched a company. 203.0.113.5 matches harbor, but one pricing visit scores 25, below the threshold of 30, so no alert yet.
- 10.0.0.9 matches nothing. Expect many visits like this on real data.
- IP addresses here are reserved documentation ranges and the companies are made up.
