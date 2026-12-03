# Improvement plan: progress (see ../NLH_IMPROVEMENT_PLAN.md)

## Phase 0 (item 1, interim)
- Started 2026-11-06: refit R from each build's 1,200 final solves, preflop re-solve (phase0.sh).

## Phase A (engineering), shared code in `nlh_improve/src`
- Item 5 (conserving payoffs): card removal only between the players who meet at a terminal;
  folded players as plain probabilities; 3-way consensus reach. Test (100bb tree, rake 0, R = 1,
  500 iterations): summed EV of the 8 seats +0.0659 (original) -> -0.0189 bb/hand (new default);
  a no-card-removal test mode gives exactly 0.0000. Original mode reproduces the old binary
  exactly (0.882 bb/100, +0.0659). RFI widths of the modes differ by <= 1 point.
- Item 6 (matrix-free terminals, un-pruned tree): no per-terminal matrices (memory O(1) per
  terminal). Pruning rules are config options (`cold_4bets`, `multiway_level`). Tree sizes:
  100bb 8,057 (pruned) / 60,343 (cold 4-bets) / 112,379 (+ 3-way 3-bet pots);
  200/300bb 16,395 / 74,736 / 133,022. Rough timing (100bb, shared cores): 0.8 s and 1.5 s per
  iteration for the two larger trees. Warm starts between rounds planned to keep the loop affordable.
- Item 4 (hand-type R regression): `src/rreg.py`; leave-one-spot-out RMSE of class R
  0.233 -> 0.229 (300bb n4) and 0.214 -> 0.211 (n5); pairs +0.11..0.15, suited +0.05..0.10.
  Small gain: most of the class-level error is 12-flop sampling noise (Phase C uses 30-50 flops).
- Items 7, 8 and checkpoints: the runner reads `postflop_max_raises` and
  `postflop_allin_extra_frac` from the config; `RIVER=1` solves flop to river. Mid-solve
  checkpoints every 600 s (`<prefix>.ckpt`), removed on completion. Kill-and-resume test: the
  resumed solve is bit-identical to an uninterrupted one (values, strategies, EVs).
- Preflop warm start (item 2): regrets from the previous round, strategy sums cleared, iteration
  count continued (restarting it discards the regrets: 4.5 vs 1.0 bb/100). Same-payoff test:
  0.19 bb/100 after 50 warm iterations (cold: ~10 after 100).
- River correction (item 8): `src/river_corr.py` (river R / turn-end R per spot, side, class,
  shrunk to buckets; group averages for unsolved pairs), applied by `rmodel.py` via RIVER_CORR.
- Phase C pipeline: `src/pipeline2.py` (resumable; per-round durable checkpoints in each build's
  `checkpoints/`, milestones with strategies). Phase D checks: `src/validate2.py` (conservation,
  convergence log, river error).
- Phase 0, 100bb: RFI 9.3/11.5/14.7/16.2/25.1/37.7/46.1 -> 9.7/12.6/15.3/16.9/24.7/39.8/52.4
  (R refit on all 100 flops, 50/50 with the final R); SB limp 4.1 -> 0.7.
- Phase 0 done (11:43). RFI UTG/UTG1/LJ/HJ/CO/BTN/SB, final -> refit on all 100 flops:
  200bb 11.4/12.7/14.8/19.3/24.5/35.3/51.5 -> 11.2/12.9/16.7/20.1/25.3/34.1/53.7;
  300bb 10.0/11.8/14.8/18.4/20.8/38.2/38.7 -> 10.6/13.4/16.7/18.4/22.2/38.4/44.0 (SB limp 15.8 -> 0.1).
  Moves are of the size of the old loops' noise. Kept as interim results (work/p0 in each build),
  not swapped into the delivered files: the stored postflop strategies belong to the old ranges.
- Phase B measurements running.

## Phase B gate decisions (2026-11-06; raw numbers in work/phaseB.txt)
- **Two raises per street: everywhere.** Turn-end solve cost 1.6-1.9x, memory ~2x (gate <= 3x).
- **River (item 8): reduced river tree** (user decision): the full river tree does not fit at 200bb/300bb
  in single-raised pots (12-35 GB). Reduced tree = one river bet size 66% + all-in, facing a river bet
  fold or call only; flop and turn unchanged (2 raises). 40 iterations, BTN vs BB AcJc8d, 1 thread:
  100bb SRP 371 s / 6.8 GB, 3bp 53 s / 1.1 GB; 200bb SRP 435 s / 8.5 GB, 3bp 179 s / 3.5 GB;
  300bb SRP 755 s / 12.0 GB, 3bp 221 s / 4.5 GB. Run one at a time on 4 threads, cap 400 iterations.
  Sample: srp_BTN_vs_BB, srp_SB_vs_BB, 3bp_BTN_vs_BB, 3bp_CO_vs_BTN x 4 flops (0, 25, 50, 75) per depth.
  The rake variants use the main loop's river correction (a ratio river/turn-end), not their own.
  Stored strategies stay turn-end solves.
- **Preflop tree: un-pruned (cold 4-bets and multiway 3-bet pots).** 100 iterations on 4 threads:
  100bb 8 s pruned / 46 s cold4 / 95 s cold4+mw3bp; 300bb 14 / 61 / 124 s. Final solve 5,000
  iterations ~1.5-1.7 h; loop rounds 600 warm-started iterations ~10-12 min.
- **Flops:** all 100 in every final pass. Plans: plan_100.json, plan_200.json, plan_300.json.
- 22:00 container restart; pipeline resumed (river SB vs BB Kc9c7d from its 21:27 checkpoint, ~30 min lost)
- 06:24 (Nov 7) container restart during main round 1 (calibration solves 173/390 of the 50-flop group done); pipeline resumed, solves in flight lost (~5 min)
- Budget (Nov 7): a main-loop round at 100bb takes ~6.5 h (30/50 flops per spot, two raises, ~490 solves), so 100bb Phase C is ~100+ h instead of ~18 h. Asked the user; decision: keep the plan as is (30/50 flops, full rake-variant loops).
- 200bb river step (Nov 9): with two postflop raises, 7 of 8 single-raised river solves need 12.5-21 GB
  (limit 12.5 GB) and were skipped. Decision: single-raised pots are measured with ONE postflop raise
  on both sides of the ratio (turn-end and river), plan key `river_srp_max_raises`; 3-bet pots keep two.
  Needs at 200bb: 7.1-7.6 GB (7c5d2h: BTN 11.8 GB, SB 12.55 GB -> skipped). Same setting for 300bb.
- 200bb river correction done (Nov 9 22:53): measured srp_BTN_vs_BB (BTN x1.17, BB x0.83) and 3bp_CO_vs_BTN (BTN x1.16, CO x0.87). srp_SB_vs_BB and 3bp_BTN_vs_BB had almost no calling range in the start solution (0.58 / 0.72 combos) and were skipped by the fit; those lines use the nearest group.
- Nov 10 01:07 container restart during 200bb main round 1 (91/100 slow-spot solves done); pipeline resumed, solves in flight lost (~5 min)
- Nov 11 01:59 container restart during 200bb main round 5 (58/100 slow-spot solves done); pipeline resumed, solves in flight lost (~5 min)
- 2026-11-11 06:38 UTC: container restarted during 200bb main round 6 (318 solves on disk); pipeline restarted, resumes from saved solves.
- 2026-11-11 10:28 UTC: disk allowance ran out during 200bb round 7 preflop (pipeline died, pre.* truncated). Freed space by deleting 100bb intermediate round solves and preflop state (rounds 1-9 of each loop; finished outputs, final/polish/round-10 dirs kept) and 200bb rounds 1-5 solves/state. Removed truncated main_r7/pre.*, kept its complete solves and fit; pipeline restarted. Plan: prune old round solves as each depth progresses.
- 2026-11-13 00:31 UTC: container restarted during 200bb rake0 round 5 (15 solves on disk); pipeline restarted, resumes from saved solves.
- 2026-11-13 03:07 UTC: container restarted again during 200bb rake0 round 5 (221 solves on disk); pipeline restarted.
- 2026-11-13 13:59 UTC: container restarted during 200bb rake0 round 7 (82 solves on disk); pipeline restarted.
- 2026-11-14 00:36 UTC: container restarted during 200bb rake0 round 10 (51 solves on disk); pipeline restarted.
- 2026-11-17 02:06 UTC: container restarted after 200bb Phase D finished (nothing lost); 300bb pipeline (plan_300.json) started 02:07.
- 2026-11-17 05:50 UTC: user chose option 1 for the spots the improved preflop never reaches (empty postflop files): src/fill_spots.py + src/fill.sh solve them on the original build's ranges with the improved engine and mark them in the file header note. 100bb: srp_CO_vs_BB, srp_HJ_vs_BB, 3bp_BTN_vs_BB, 4bp_BTN_vs_BB. 200bb: srp_BTN_vs_BB, srp_CO_vs_BB, srp_HJ_vs_BB, srp_UTG_vs_BB, 3bp_CO_vs_BTN, 3bp_SB_vs_BB, 4bp_BTN_vs_BB. Running alongside the 300bb river step (2 jobs).
- 17 Nov 14:47: 300bb river solves (10-12 GB checkpoints) drove the disk to 0.5 GB free on each failed checkpoint save (the temp file fills the disk before being removed). postflop.c now skips a save when free space < previous checkpoint + 1 GB (keeps the previous one); results unchanged (smoke test identical). Running solve keeps the old binary until it finishes.
- 18 Nov 00:38: container restart (300bb in main_r1, second batch at 4/390 solves); pipeline2 restarted, resumed with 386 solves to run.
- 18 Nov ~07:10: container restart (300bb main round 1 done at 07:03, round 2 just started); pipeline2 restarted 07:25 and resumed in main_r2.
- 19 Nov ~01:00: container restart (300bb main round 3, first batch 97/100); pipeline2 restarted 01:16.
- 20 Nov ~01:00: container restart (300bb main round 7, first batch 62/100); pipeline2 restarted 01:12.

- 24 Nov 00:25: 300bb container restart (fifth) during rake0 round 10, first batch at 42/100;
  pipeline2 restarted, resumes skipping finished solves.
- 24 Nov 01:08: sixth 300bb container restart, again in rake0 round 10 (first batch 24/57 left
  after the 00:25 resume); pipeline2 restarted.

- 25 Nov 00:35 — seventh container restart. pipeline2 died during cap3 round 4's preflop solve (all 330 second-batch solves and the R fit were already on disk). Restarted with the same command; it skipped the finished rounds and resumed at the cap3 round 4 preflop solve.

- 28 Nov 07:48 — the container was REPLACED (fresh clone, not a restart): every ignored folder was gone (nlh9max_300bb/work, work2, build/, the scratchpad). Last durable checkpoint: pct5 round 2 (26 Nov 20:41). The outage began some time after 26 Nov 23:55 (last watcher report), so about 1.3 days of compute were lost: the in-flight pct5 round 3 and the idle time until the session woke. Recovery from the checkpoints in nlh9max_300bb/checkpoints:
  - rebuilt the tools (make), the equity tables (build/equity work, stack-independent) and the preflop tree from config.json + plan_300.json (133,022 nodes, matches the checkpoint's reach file);
  - new src/restore_ckpt.py restores work2/<step>/ from checkpoints/<step>/: milestones (start, final, polish, polish2, main_last) get their float16 strategy/EV widened to float32 and renormalised; the restored polish2 and final reproduce the committed RFI widths exactly (UTG 11.8 ... SB 50.2 | limp 1.2, and 11.8 ... 52.3 | 0.5);
  - round checkpoints keep no strategy, so preflop_report.summary() now falls back to the round's summary.json when its strategy is missing (used for the rake0/cap3 round-10 results in the rake report and validation);
  - pipeline2.py: with work/tree.txt gone, the start checkpoint decides whether the tree is new;
  - the full postflop pass of the final solve is not re-run (polish/polish2 already used it; Phase D re-solves its own 100-flop pass on polish2);
  - pct5 rounds 1-2 kept only their R fits: their R files are rebuilt from those fits (rmodel, same running average) and their preflop state re-solved — round 1 cold (5000 iterations, no state left to warm-start from), round 2 warm from it (+600, as in the loop). The rebuilt widths are compared with the committed ones before round 3 runs on them.

### 28 Nov 09:45: 300bb pct5 r1/r2 rebuilt, round 3 started
- Equity tables recomputed. The pct5 r1 and r2 preflop solves were rebuilt from their committed fits (r1 cold, 5000 iterations; r2 warm, 600 iterations).
- Rebuilt opening ranges against the committed ones:

  | Round | UTG | UTG1 | LJ | HJ | CO | BTN | SB |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | r2 committed | 13.4 | 15.2 | 18.9 | 24.6 | 31.7 | 42.5 | 38.2 |
  | r2 rebuilt | 13.7 | 14.9 | 19.5 | 23.8 | 31.6 | 41.8 | 60.1 |

- Every position except SB agrees to within 1 point. SB was already the unstable spot in this loop: it moved from 28.6 to 49.7 between r1 committed and r1 rebuilt.
- Decision: keep the committed summary.json as the round 3 reference, so the move history stays consistent. Round 3's SB move may come out inflated. That costs at most extra rounds, because convergence needs two rounds with moves of 0.5 or less.
- pipeline2 resumed at pct5 round 3 at 09:43.

### 30 Nov 16:12: 300bb pipeline2 done; Phase D started
- The pct5 loop reached the round cap without converging.
  - Round moves 3–10: 12.46, 1.08, 2.39, 4.01, 1.14, 2.78, 2.91, 1.41.
  - Final RFI (r10): UTG 11.6, UTG1 13.9, LJ 17.0, HJ 21.4, CO 33.2, BTN 42.4, SB 45.4.
  - SB oscillated between 45 and 52 from round 4 on. Every other position stayed within about 1 point over the last 4 rounds.
- PIPELINE2_DONE at 16:12. A tail script started phaseD.sh immediately and runs fill.sh (4 jobs) after it.

### 30 Nov 22:42: container restart during Phase D
- The container restarted with files intact; only processes stopped.
- Phase D was at 535/1400 deliver solves.
- Restarted the tail chain (phaseD.sh then fill.sh). phaseD.sh skips finished solves, so nothing is lost beyond the in-flight solves.
- The old deliver solves.log is kept as solves.log.pre_restart.

### 1 Dec 07:05: 300bb Phase D and fill done
- Phase D finished at 06:55 with PHASED_DONE. 1,400 deliver solves; 6 end above 0.5% of the pot, all in srp_UTG_vs_BTN (worst 2.745%).
- fill.sh first failed because work/final/ranges, the original build's ranges, was lost with the replaced container.
  - The only spot to fill is 3bp_UTG_vs_BB.
  - Its original ranges were rebuilt from the committed original preflop.json (5% steps) with src/rebuild_orig_3bp_utg.py: 52.1 / 17.6 combos against the original 51.5 / 17.7.
  - fill.sh then solved 100 flops (worst 0.500%) and re-packed and re-validated.
- The 300bb REPORT.md now has section 0.

### 1 Dec 18:00: 200bb converging loop (pipeline3) started
- Goal (user): the 200bb RFI widths move <= 0.5 points two refits in a row.
- Work folder rebuilt from checkpoints (tree 133,022 nodes, equity tables from 300bb, restored polish2 reproduces its widths exactly).
- Diagnosis, fixed R = polish2's, cold preflop solve: RFI widths at 600/1200/2000/3000/4000/5000 iterations, BTN 76.1/73.1/71.4/70.8/70.0/69.6, SB 28.1/27.3/27.2/27.0/27.0/27.0, CO 28.5/26.7/25.5/26.3/26.4/26.5. The pipeline2 rounds (600 warm iterations) were not converged for their own R; that lag fed into the next R fit.
- New loop src/pipeline3.py: all 100 flops every round (no 30-flop subset), R = equal-weight average of the polish2 R and every round's raw fit, preflop warm-started and run in 1,000-iteration chunks until no width moves > 0.2 between chunks (2,000-7,000). Start: the 8,000-iteration fixed-R solve. Checkpoints: checkpoints/p3_r<k>/, progress in nlh9max_200bb/PROGRESS3.md.
- 2026-12-01 22:02 UTC: container restarted during 200bb p3 round 1 (516 solves on disk); loop restarted, resumes from saved solves.

- 2 Dec 16:30 — 200bb converging loop: rounds 1-4 largest RFI moves 5.82 / 3.85 / 1.43 / 2.65 (not converging).
  Cause: only ~6 spots are reached per round and the marginal ones come and go (srp_UTG_vs_BB in round 3,
  srp_CO_vs_BTN in round 4); the hand-type regression that sets R for ~6,470 of 7,321 flop terminals was refit
  on that changing 6-spot sample, so raw R moved by median 0.26 between rounds 3 and 4. Fix (pipeline3.py,
  from round 5): the regression and solved-spot R use the pooled fits of all rounds (newest fit per spot wins);
  on round 4's data this is 8 spots and moves raw R by median 0.04. Loop restarted in round 5 (pass resumed).

- 2 Dec 22:07 — container restart during the 200bb loop's round 6 pass (211 of ~700 solves kept); run3.sh relaunched, pass resumes.

- 3 Dec 02:20 — 200bb round 6: largest RFI move 0.94 (rounds 5/6: 1.44, 0.94). Its preflop hit the 7,000-iteration
  cap with BTN still drifting (63.0 -> 65.4 at fixed R); PF_MAX raised to 10,000 (env PF_MAX) and the loop
  restarted in round 7's pass (finished solves kept).

- 3 Dec 04:30 — 200bb round 7: largest RFI move 2.04 (BTN 65.4 -> 63.3, SB 29.8 -> 30.7); every other seat moved <= 0.2.
  Diagnosis (pre.evact of round 7): BTN opening is close to indifferent over most of the hand space -- 80% of combos have
  |EV(open) - EV(fold)| < 0.02 bb (72o open 67% at -0.0002 bb, K5o 52% at +0.0001 bb), because the blinds play 3-bet-or-fold.
  The BTN width is therefore weakly identified: swapping round 6's RFI strategies for round 7's against round 7's opponents
  changes EV by 0.05 bb/100 (BTN) and 0.12 bb/100 (SB), below the preflop solve's own exploitability (~0.22 bb/100).
  The 0.5-point width rule cannot settle on such a flat direction; an EV-based criterion is proposed to the user.

- 3 Dec 14:53 — 200bb converging loop ended at the 10-round cap (P3_DONE work2/p3_r10/pre). Delivery (phaseD3.sh):
  100-flop pass on round 10's ranges done 18:30 (500 solves, 7 reached spots).
- 3 Dec 20:30 — fill corrected: the first fill used checkpoints/start, which is an early solve on the improved
  tree, NOT the original build (BB vs BTN 115.8 combos vs the original 42.1). Stopped after 72 solves (deleted).
  New src/fill_orig.py: the 7 spots the v2 delivery already filled on the original build's exact ranges keep
  their committed postflop files (same ranges, engine, pot and stack); the other unreached spots get ranges
  rebuilt from the original preflop.json (git c16858d^). The 3 newly unreached spots (srp_BTN_vs_SB,
  srp_CO_vs_BTN, srp_UTG_vs_BTN) are empty in the original build too (no flats), so they stay unreached and
  nothing needed solving. Pack and validation run on that.
