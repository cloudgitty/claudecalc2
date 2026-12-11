# Progress, NLH 9-max straddle 400bb

- 11 Dec 02:08 UTC: build folder set up; config.json = the 200bb straddle config with stack_bb 400 and
  postflop_allin_extra_frac 0.5 (all-in option where a non-river bet commits > 50% of the stack).
  Equity tables (stack-independent) and the flop clustering reused, as the 400bb prompt allows.
- Stage 1: preflop tree 926,138 nodes (542,747 decisions, 51,613 flop terminals of which 43,627 in 4-bet
  pots, 221,307 all-in terminals), 2.7x the 200bb tree: 4-bets are no longer all-in (40% rule: 0 nodes),
  so 4-bet pots get call / 5-bet-jam decisions and flop play.
- Throughput: 50 preflop iterations in 366 s on 4 cores (200bb: 155 s), about 2 h per 1,000 iterations.
- Stage 3 (fixed R, 4,000 iterations, ~8 h) started 02:12 UTC.
