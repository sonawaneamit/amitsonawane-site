# Notes (EXAMPLE DATA)

- `analyze`: provider_a is cheapest per email hit but only found half the records. provider_c finds the most and costs the most, so it goes last in the order.
- `resolve` at a 0.7 line: r1 stops at provider_a, r2 falls through to provider_b, r3 keeps a low-confidence value for review, r4 has no data and the full cost was spent finding that out.
- These numbers are invented. Run the 200-record sample on your own records before you set an order.
