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
- Stage 3 speed: 50 iterations in ~6.5 min on 4 threads (~2.2 h per 1,000 iterations, as at 400bb);
  4,000 iterations should end ~06:40 UTC on 12 Dec.
- 22:07 UTC, user-approved to cut wall time: 3 helper cloud sessions (4 cores each) solve postflop shares
  1-3 (flop index % 4) of every postflop pass; this session solves share 0, then takes over any share whose
  helper is silent for 45 min. Engine: src/remote_postflop.py (owner; drop-in for run_postflop.py, active
  only with REMOTE_HELPERS=3), src/remote_worker.py (helpers), src/remote.py (hand-off through append-only
  scratch branches xfer600-jobs, xfer600-s1..s3; GitHub releases are not allowed for cloud sessions, and
  cloud sessions cannot delete branches, so these branches and xfer600-test are to be deleted by hand
  after the run). The solves themselves are unchanged and deterministic: same program, same inputs.
  Preflop stays serial in this session.
- 12 Dec ~01:20-01:37 UTC: all four cloud containers restarted once; work files survived, jobs were
  re-launched and stage 3 resumed from its checkpoint (iteration 1,600). It ran faster after the restart.
- Stage 3 done 12 Dec 05:19 UTC: 4,000 iterations, exploitability worst 0.761 bb/100 (SB), all other seats
  <= 0.16 (STR 0.095). Sum EV -0.8033 bb (= -rake).
- Step 4 (postflop throughput test, flops 0 and 50, all reached spots) started 05:19 UTC through the
  helpers. Reached spots and SPRs: srp 10 HU spots SPR 37-44, limp_STR_vs_BB SPR 133, 3bp 6 spots SPR
  9.1-14.7, 4bp SPR 3.4-5.3 (full list in the estimate below). Not reached: srp_CO_vs_BTN, limp_SB_vs_BB.
