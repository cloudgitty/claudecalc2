# Progress, NLH 9-max straddle 600bb

- 11 Dec: folder set up for a run on the user's laptop: PROMPT.md, config.json / config2.json (the
  400bb straddle configs with stack_bb 600 and postflop_allin_extra_frac 0.4), flops.json, combos.json,
  SETUP.md (steps). Nothing solved yet.

## Run in a cloud session (4 cores, 15 GB RAM), started 11 Dec 21:32 UTC

- Stage 0: engine built with gcc 13 (Linux); rake unit tests pass.
- Stage 1 (21:54 UTC): exact equity tables in 21.5 min (85 CPU-min). Preflop tree 926,138 nodes (542,747
  decisions, 110,471 folds, 51,613 flop terminals: srp 450 HU + 756 3-way, 3bp 6,744, 4bp 43,627, limp 8 HU
  + 28 3-way; 221,307 all-in terminals, all 5-bet jams). The 40% 4-bet rule fires at 0 nodes (largest
  4-bet, 2.8x a 6x squeeze, is far below 240bb), so the tree has the same shape as at 400bb; only the
  stacks differ. Tree tests pass (the 40%-rule check now depends on the depth: at 600bb a 4-bet over a
  36bb squeeze stays a 90bb raise).
- Stage 3 (fixed-R preflop, 4,000 iterations, 4 threads) started 21:54 UTC by work2/stage3.sh (nohup).
