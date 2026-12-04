# NLH 9-max high-rake with a UTG straddle: 200bb, then 400bb, then 600bb

Plan for the three straddle tasks (`NLH_9max_highrake_{200,400,600}bb_straddle_GTO_PROMPT.md`).
The 200bb build runs first; 400bb and 600bb reuse its code, the hand equity tables and the flop
clustering only (no results across depths, as the prompts require).

## 1. What the 8-handed builds taught, and what changes here

| # | Lesson (8-handed 100/200/300bb builds) | Change for the straddle builds |
| --- | --- | --- |
| 1 | The preflop <-> R loop did not converge for 20 rounds. Causes: preflop solved only 600 iterations a round (widths still moved 6 points at fixed R), R fitted on 30 calibration flops then on 100, undamped R updates, and the R regression refit on a changing set of 5-7 reached spots | Built in from round 1 (`pipeline3` design): R fitted on all 100 flops every round; preflop solved in 1,000-iteration chunks until no width moves > 0.2; R averaged over rounds (step 1/(k+1)); spot fits pooled over rounds for the regression |
| 2 | Some widths never settle because the hands at the margin are almost exactly break-even (8-max 200bb BTN: 80% of combos within 0.02 bb of fold). The 0.5-point rule then measures noise worth < 0.2 bb/100 | Report two measures every round from the start: width moves (the prompt's 0.5-point rule) and the EV change of each seat's strategy (bb/100). Stop after two rounds that meet the width rule, cap 8 rounds; report both either way |
| 3 | The turn-end model understates what the in-position player realises (river solves: BTN x1.17 vs BB at 200bb) and river trees with two raises needed 12-21 GB at 200bb | River correction from the start, on reduced river trees (one raise in single-raised pots); budget the river memory per depth before solving (worse at 400/600bb) |
| 4 | 3-bet-or-fold equilibria left 3-10 of 15 requested spots unreached; filling them from another build's ranges confused the deliveries (a wrong-range fill had to be undone) | A spot the equilibrium does not reach is delivered `"reached": false` with no flops and listed in REPORT.md. No fills from other runs |
| 5 | The rake-0 control ran with its own, earlier R, so "rake tightens every range" compared two different R states and failed for reasons unrelated to rake | Rake 0, cap 3bb and rake 5% go through the same converged loop as the main run, warm-started from it, with the same rules |
| 6 | Time estimates were low (a delivery pass of full-depth solves: ~5 min per deep single-raised solve) | Measure throughput in the first hour of each stage and write the estimate before committing; ask before any overrun of more than 50% |
| 7 | Container restarts every 1-2 days; watchers over 2 h are killed | Every step resumable; durable checkpoints committed per round; background watchers <= 6,600 s |
| 8 | Narrow ranges (a few combos) make the postflop solver diverge | Divergence guard (keep the best iterate) on every solve; flag spots with < 10 live combos |
| 9 | Seat labels were mixed up once in a progress note | Every table is printed from code with the seat names, never typed by hand |
| 10 | The independence payoff approximation is not money-conserving (-0.022 bb/hand) | Keep the normalisation; report the conservation check per depth |

## 2. Engine changes for the straddle game

The 8-handed engine (`nlh_improve/`) hard-codes 8 seats, blind-only limps and SB/BB-first
postflop order. New engine folder `nlh_straddle/` (copied from `nlh_improve/`, then generalised):

- **Seats from config:** 9 seats (STR, UTG1, UTG2, LJ, HJ, CO, BTN, SB, BB), preflop order UTG1 ...
  BB then STR, postflop order SB, BB, STR, UTG1 ... BTN, posts 0.5 / 1 / 2 bb.
- **Preflop actions:** open 6bb (SB 7bb); limp (call 2bb) for every seat; STR option (check or raise);
  iso-raise over limpers 8bb in position, 10bb out of position (read as 4x / 5x the straddle);
  3-bet 3x / 5x, squeeze +1x, 4-bet 2.5x / 2.8x with the 40%-of-stack all-in rule (counted and
  reported), 5-bet all-in.
- **Tree pruning (defaults, all in config and REPORT.md):** at most **3 players see a flop**; 3-way
  pots only in limped and single-raised pots; at most **2 limpers**; cold 4-bets allowed. That is
  about 212,000 decisions and 134,000 terminals (prototype count), 2.6x the 8-handed tree, so
  about 40 min per 1,000 preflop iterations on 4 cores. 4 players to the flop (291k decisions) or
  3-way 3-bet pots (395k) cost 1.4-1.9x more and are not affordable inside the loop.
- **Multiway payoff:** best-placed heads-up R x 0.92 per extra player (prompt default), 3-way equity
  from the exact-all-in-fitted model (to be re-measured), flagged as a weak point.
- **Postflop:** the bet tree as listed (33 / 66 / 125%, raises 2.5x or all-in, donk 33% on the flop
  only), plus the all-in option where a bet would commit > 60% (200bb), > 50% (400bb) or > 40%
  (600bb) of the remaining stack on the flop or turn. Turn-end solves with the river correction;
  the river is a modelled terminal in every stored strategy (stated per spot in REPORT.md).
- **Spots (20 heads-up):** 12 single-raised and limped (BTN vs BB/SB/STR, CO vs BTN/BB/STR, HJ vs BB,
  UTG1 vs BB, SB vs BB, SB-complete vs BB limped, STR option vs BB limped, UTG1 vs BTN), 6 3-bet pots
  (BTN vs BB, BTN vs STR, CO vs BTN, HJ vs CO, UTG1 vs BB, SB vs BB), 2 4-bet pots (BTN vs BB,
  CO vs BTN). All 100 flops for every reached spot.

## 3. Stages and estimates (200bb; 4 cores)

| Stage | Work | Estimate |
| --- | --- | --- |
| 1 | Generalised tree, config, solver for 9 seats; unit tests (posts, order, sizes, rake) | 4-6 h |
| 2 | Rake model tests; equity tables reused from the 8-handed build; flops reused | 1 h |
| 3 | First preflop solve with fixed R, to convergence | 3-4 h |
| 4-6 | Converging loop: per round a 100-flop turn-end pass on every reached spot (about 1,200-1,600 solves) plus a converged preflop solve; river correction once, after round 2 | 9-12 h a round, 6-8 rounds: 60-95 h |
| 7 | Delivery pass on the final ranges (full depth, all flops) | 12-18 h |
| C | Rake variants (rake 0, cap 3bb, rake 5%) through the same loop, warm-started, 3-4 rounds each | 60-90 h |
| 8 | Packing, validation, REPORT.md | 2-3 h |
| | **Total 200bb** | **about 150-220 h wall clock** |

400bb and 600bb: deeper postflop trees (more all-in branches, SPR 25-45) make each solve 1.5-2.5x
slower and the river correction needs smaller trees; first estimates 200-300 h (400bb) and
250-400 h (600bb). Each is re-estimated from measured throughput before its loop starts; the
flop count (floor 30 / 20 / 16) and the river detail are the reduction steps the prompts allow,
and none is taken without asking first.

## 4. Checkpoints

As in the 8-handed builds: `work/` holds resumable intermediates; `checkpoints/<step>/` holds
the durable per-round state (summary, logs, gzipped fit and R, float16 strategy at milestones),
committed after every round; `PROGRESS.md` has one line per stage and per round.
