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

## Time estimate (step 4, 12 Dec 06:15 UTC)

- Step 4: 18 reached spots on flops 0 and 50, 05:19-06:15 UTC. Every solve reached the 0.5% target.
  Seconds per solve (1 core), flop 0 / flop 50:
  limp_STR_vs_BB 1823 / 3300 (SPR 133, the slow spot); srp_BTN_vs_STR 158 / 302; srp_CO_vs_STR 132 / 259;
  srp_SB_vs_BB 81 / 145; srp_BTN_vs_BB 57 / 95; srp_CO_vs_BB 29 / 88; srp_HJ_vs_BB 24 / 76;
  srp_UTG1_vs_BB 19 / 67; srp_UTG1_vs_BTN 33 / 64; srp_BTN_vs_SB 14 / 18; 3bp 6 spots 5-38 each;
  4bp_CO_vs_BTN 5 / 10, 4bp_BTN_vs_BB 1.5 / 3. Peak memory 503 MB (limp).
- Postflop per round: ~960 s for the 17 fast spots + ~2,560 s for the limped pot per flop, so ~98 CPU-h on
  100 flops, ~6 h wall on the 16 cores of this session plus 3 helpers (allow 5-8 h: flop 50 was ~1.8x
  slower than flop 0).
- Preflop per round (this session only, 4 cores): 2-4 chunks of 1,000 iterations at ~1.65-2.2 h each,
  typically ~6 h; the cap of 10 chunks would be ~19 h.
- About 13 h per round. Rounds: up to 8 in the main loop + 3 rake variants x 4 = 20; plus the river
  correction once (6 spots x 12 flops, ~4 h) and deliver_str.sh (final 100-flop pass and packing, ~8 h).
- Estimate: ~275 h wall (~11.5 days), finishing about 23 Dec; ~1,500 CPU-h postflop (16 cores) plus
  ~1,000 CPU-h preflop (4 cores). Bad case (long preflop chunks every round): ~400 h, about 29 Dec.
  Both are before the user's deadline of 4 Jan.

## Main loop

- Main loop (pipeline3, tag p3) started 12 Dec 09:41 UTC (the container restarted at 09:40, just before),
  with the 3 helpers. work2/main.sh relaunches it after a restart.
- Round 1 postflop: 17 fast spots on 100 flops 09:41-11:36 (1.9 h); limp_STR_vs_BB on 100 flops
  11:36-17:35 (6 h; helper 1 runs ~40% slower than the others and finishes last). R fitted on 17 spots.
- Round 1 preflop: chunk moves 99 / 2.31 / 1.10 / 0.69 / 0.47 / 0.27 / 0.23 / 0.24 (RFI points), 1.6 h
  per chunk; the moves have flattened at ~0.23 (a slow steady drift, UTG2/LJ +0.1-0.2 a chunk), above
  the 0.2 tolerance, so the round runs to the 10-chunk cap (~09:45 13 Dec): ~24 h for round 1 against
  the 13 h estimated. Worst exploitability 1.9 bb/100 at 11,000 iterations (5,000 + 6 chunks).
- Revised: if later rounds also hit the cap, ~24 h a round; with the main loop stopping after ~4-5
  rounds that is ~430 h in all (~2 Jan), up to ~500 h if it needs all 8 rounds. Over the 410 h
  limit (estimate + 50%): asked the user.
- Round 2 (12-13 Dec): 15 spots reached (BB never flats a BTN open, nobody flats CO/UTG1 opens, SB
  never limp-calls). Postflop 1.5 h (limped pot now ~7 min a flop). limp_STR_vs_BB hits the 1,000-
  iteration solver cap on part of its flops: 21/100 flops above 0.5% in round 1 (max 0.69%), 47/100 in
  round 2 (max 1.24%); all other spots reach 0.5% on every flop.
- River correction (round 2, 12 flops): 4 spots reached of the 6 configured (srp_BTN_vs_BB and
  srp_CO_vs_BTN not reached). srp_BTN_vs_STR river solves need 6-11 GB, over river_mem_mb 6000: re-run on
  the helpers with 12 GB (work2/river_fix.sh), the correction recomputed with it (corr_partial.json is the
  first, 3-spot version used by round 2's preflop; rounds 3+ use corr.json). Flops 8 and 16 of that spot
  are still missing (this session's share; they do not fit next to the preflop solve), so it has 10 of
  12 flops. All its river solves stop at river_maxit 400 at 1.2-3.3% exploitability; the 3bp spots
  reach 0.4-2.4%.
- 13 Dec 12:56: rmodel.py was OOM-killed (reach of all 926k nodes in float64, ~11 GB). Fixed (only
  flop-terminal reach is kept; round 1's rfile reproduced byte for byte; peak 3.1 GB); loop restarted.

### 13 Dec, 17:30 UTC: user decisions on run time and accuracy
- **Preflop stopping rule (option 3):** the main high-rake run keeps a chunk move of 0.2 or less; the rake
  variants (rake0, cap3, pct5) stop at 0.3. `pipeline3.py` reads `PF_TOL` from the environment (default 0.2);
  `chain_str.sh` passes 0.3 to the variants (restarted; it was only waiting).
- **Postflop iteration cap 2,000 from round 3 on** (was 1,000): `postflop_maxit` in `work2/config2.json`, applied
  by `remote_postflop.py` to every turn-end job that sets no `MAXIT`. Solves that reach 0.5% stop early, so only the
  limped pot's slow flops use the extra iterations.
- **River re-run of srp_BTN_vs_STR:** all 12 river flops at 1,000 iterations (was 400, and flops 8 and 16 were
  missing), all on the helpers with 12 GB (`work2/river_rerun.sh`). The new `corr.json` is used from the next R model
  step after it finishes; the 400-iteration files are kept as `river_400it/` and `corr_400it.json`.
- `remote_postflop.py`: a helper still busy with an earlier job counts as alive (any new post on its channel), so a
  queued job waits for it instead of moving its share to this machine after 45 minutes; `REMOTE_NO_GAPFILL=1`
  skips the local gap fill (for solves too big to run here).

### 14 Dec, 00:00 UTC: river re-run of srp_BTN_vs_STR done
- 12 of 12 flops (8 and 16 added). Three solves (flops 0, 75, 91) ran in full memory and reached 0.5% in 660-940
  iterations; nine needed the solver's compact (memory-saving) mode and stopped at the 1,000 cap at 2.0-3.3%, about
  where the 400-iteration solves stood: in compact mode more iterations hardly help.
- New correction: STR (out of position) 0.912, realised share 0.399 -> 0.360; BTN 1.096, 0.427 -> 0.455 (was 0.928 and
  1.052 on 10 flops at 400 iterations). The other three spots are unchanged. Used from round 3's R model on;
  the old one is kept as `checkpoints/river/corr_400it.json`.
- Round 2 preflop: chunk moves 0.29 / 0.27 / 0.34 / 0.66 / 0.41 (BTN open 70.7% -> 72.1%); likely stops at the
  10-chunk cap (23,000 iterations) around 06:00 UTC.

### 14 Dec, 02:16 UTC: round 2 done, revised estimate
- Round 2 preflop stopped after 8 chunks (21,000 iterations), last chunk move 0.12. RFI
  12.3/12.9/16.7/20.9/27.2/35.3/39.5/72.2; largest move from round 1 1.87 (BTN), so not yet stable.
- Round 2 took ~18 h (incl. the river step and the rmodel crash). Elapsed since the main loop started: ~41 h.
- Estimate of the rest: main loop 3-6 more rounds at ~16 h (2-3 h postflop with the 2,000 cap, 6-10 preflop
  chunks of 1.7 h) = 50-95 h; rake variants 12 rounds at ~10-14 h (preflop stop 0.3) = 120-170 h; delivery ~5 h.
  Total ~215-310 h, finishing about 21-26 Dec: inside the 410 h limit and before 4 Jan.

### 14 Dec, 10:01 UTC: round 3 done
- Postflop pass 2.5 h (02:16-04:47); 2 of 1,500 solves above 0.5% (max 0.60%), the 2,000 cap used by a few limp flops.
- Preflop stopped after 3 chunks (24,000 iterations), last chunk move 0.16. RFI 12.3/12.9/16.8/21.3/25.7/37.9/41.2/72.2;
  largest move from round 2 2.62 (CO 35.3 -> 37.9, with the new river correction), so not yet stable.
- Round 3 took 7.75 h, well under the ~16 h assumed in the estimate.

### 14 Dec, 18:59 UTC: round 4 done
- Postflop pass ~2 h (10:01-12:08); 1 solve above 0.5% (0.80%). Preflop 4 chunks (28,000 iterations), last move 0.13.
- RFI 11.1/13.0/16.3/20.9/25.6/39.0/41.3/70.0; largest move from round 3 2.21 (SB 72.2 -> 70.0; CO +1.1, STR -1.2).
  Round moves so far 58.3 / 1.87 / 2.62 / 2.21: not yet shrinking; the loop stops at 8 rounds at the latest.
- Round 4 took 9 h.

### 15 Dec, 09:19 UTC: round 5 done
- Postflop pass ~2.25 h (18:59-21:14). Preflop 6 chunks (34,000 iterations), moves 99 / 0.74 / 0.28 / 0.27 / 0.25 / 0.17.
  All four containers restarted at least once overnight (this one at ~00:31, during chunk 3); resumed from the saved
  chunk, nothing lost. Chunks took ~2.1 h after the restart (1.7 h before).
- RFI 10.6/13.3/16.1/20.5/25.1/38.4/38.8/65.7; largest move from round 4 4.32 (SB 70.0 -> 65.7; BTN -2.5).
  Round moves 58.3 / 1.87 / 2.62 / 2.21 / 4.32: not shrinking; SB RFI has fallen 72.2 -> 70.0 -> 65.7 in two rounds.
- Round 6 spots: 8 not reached heads-up (srp_BTN_vs_BB, srp_BTN_vs_SB, srp_CO_vs_BTN, srp_SB_vs_BB, srp_UTG1_vs_BTN,
  limp_STR_vs_BB, 3bp_HJ_vs_CO; limp_SB_vs_BB is 3-way). In each the caller has no flat-call combos. To check for the report.
- Round 5 took 14.3 h. Elapsed 84 h. Likely total ~295 h (about 24 Dec); worst case (every remaining preflop solve
  at the 10-chunk cap) ~445 h, over the 410 h limit: the user will be asked if the variants trend that way.

### 15 Dec, 15:14 UTC: round 6 done
- Postflop pass 1.3 h (09:19-10:36): limp_STR_vs_BB is no longer reached (BB range empty), so its slow job solved nothing.
- Preflop 2 chunks (36,000 iterations), last move 0.18. RFI 10.6/13.0/15.9/20.3/24.8/37.8/38.3/64.2;
  largest move from round 5 1.46 (SB 65.7 -> 64.2). Round moves 58.3 / 1.87 / 2.62 / 2.21 / 4.32 / 1.46.
- Round 6 took 6 h. Elapsed 90 h.

### 16 Dec, 00:51 UTC: round 7 done
- Postflop pass 1.1 h (15:15-16:21); 3bp_SB_vs_BB newly unreached (8 heads-up spots skipped, plus 3-way limp_SB_vs_BB).
- Preflop 4 chunks (40,000 iterations), moves 99 / 0.57 / 0.28 / 0.12. RFI 10.4/13.0/16.0/20.1/24.7/39.6/37.5/63.3;
  largest move from round 6 1.74 (CO 37.8 -> 39.6; BTN -0.8, SB -0.9). Round moves 58.3 / 1.87 / 2.62 / 2.21 / 4.32 / 1.46 / 1.74.
- Round 7 took 9.6 h. Elapsed 99 h. Round 8 is the last main round (cap); then the rake variants.

### 16 Dec, 07:13 UTC: round 8 done, main loop ended at the round cap
- Postflop pass 0.9 h (00:51-01:54; three of the four containers restarted mid-pass at ~01:13 and resumed).
  Two srp_UTG1_vs_BB solves (QcTc2d, QcTc7d) hit the 2,000 cap at ~5% for one player (BB range ~2 combos); all others <= 0.5%.
- Preflop 3 chunks (43,000 iterations), moves 99 / 0.80 / 0.11 (this container restarted at ~05:30, between chunks).
  RFI 10.7/12.9/16.0/20.1/24.7/39.1/36.7/62.0; largest move from round 7 1.31 (SB 63.3 -> 62.0).
- Round moves 58.3 / 1.87 / 2.62 / 2.21 / 4.32 / 1.46 / 1.74 / 1.31: the stability test (2 rounds <= 0.5) was not met;
  the loop stopped at the 8-round cap and work2/p3_r8/pre is the main result. The report will say so.
- Round 8 took 6.4 h. Main loop 12 Dec 09:41 - 16 Dec 07:13 (93.5 h); elapsed since the start 105.7 h.
- Deleted the preflop solver state of rounds 1-6 (~18 GB); their fits stay (they are pooled). Disk 30%.
- Rake variants (rake0, cap3, pct5; 4 rounds each, preflop stop 0.3) started 07:13 by chain_str.sh.

### 16 Dec, 16:21 UTC: rake0 round 1 done
- Postflop 1.3 h (07:13-08:31), then preflop 4 chunks from the p3_r8 state (47,000 iterations), moves 99 / 1.42 / 0.33 / 0.16.
- RFI 8.0/9.4/11.5/16.4/19.9/38.4/30.5/52.3 (raked main result 10.7/12.9/16.0/20.1/24.7/39.1/36.7/62.0):
  every position opens tighter without rake; largest move 9.65 (STR). Round took 9.1 h. Elapsed 114.8 h.

### 20 Dec, 01:34 UTC: rake0 round 2 done
- Postflop pass 21:21 16 Dec (325 solves, ~68k-node trees). Container restart and idle gap; preflop resumed 19 Dec 23:31 UTC.
- Preflop chunks to 50,000 iterations, moves 99 / 0.74 / 0.26 (stop at 0.3).
- RFI 7.9/10.4/14.2/17.1/21.4/33.2/32.6/54.0; largest move 5.23 vs round 1. Round 3 starts now.

### 20 Dec, 10:12 UTC: rake0 round 3 done
- Postflop pass 05:21 UTC (325 + 25 solves over helpers 1-3 and this machine, 0 cap hits, worst 0.500%; limp_STR_vs_BB reached again, 25/25). Helper 2 finished its last share at 05:02 UTC.
- Preflop chunks to 53,000 iterations, moves 99 / 0.61 / 0.28 (stop at 0.3).
- RFI 7.6/11.3/15.0/19.5/22.2/36.2/34.9/55.2; largest move 3.03 (round 2: 5.23). Round 4 starts now.
- Elapsed since the run began (11 Dec 21:32 UTC): 204.7 h. The 146 h figure in an earlier note was miscounted; 114.8 h at 16 Dec 16:21 is the right anchor.

### 20 Dec, 17:55 UTC: rake0 round 4 done (rake0 variant complete, 4 rounds)
- Postflop pass 13:01 UTC (250 solves + 25 limp_STR_vs_BB solves; 0 cap hits, worst 0.500%).
- Preflop chunks to 56,000 iterations, moves 99 / 1.09 / 0.24 (stop at 0.3).
- RFI 8.2/11.5/15.4/20.6/23.0/37.3/36.5/59.5; largest move 4.27 (round 3: 3.03). Round 4 moved more than round 3, so the variant hit the 4-round cap before the stability test.
- cap3 (round 1) started 17:55 UTC. Elapsed since the run began (11 Dec 21:32 UTC): 212.4 h.

### 21 Dec, 00:09 UTC: cap3 round 1 done
- Postflop pass 19:15 UTC (275 solves + limp_STR_vs_BB follow-up, which was empty in this variant; 2 cap hits in srp_UTG1_vs_BB: QcTd3h 5.171% / 0.000%, QcTc7d 4.967% / 0.001%; the rest <= 0.5%).
- Preflop chunks from the p3_r8 state (43,000 iterations) to 46,000, moves 99 / 0.99 / 0.20 (stop at 0.3). Rake 10%, cap 3 bb.
- RFI 9.9/11.7/15.4/19.4/24.8/39.9/33.5/57.3; largest move 4.66 (the first round of this variant, so it is compared with the raked main-loop state).
- cap3 round 2 starts now. Elapsed since the run began (11 Dec 21:32 UTC): 218.6 h.

### 21 Dec, 05:44 UTC: cap3 round 2 done
- Postflop pass 02:31 UTC (250 solves + limp_STR_vs_BB follow-up, 25/25 in this variant). 3 cap hits, all srp_UTG1_vs_BB: QcTd3h 5.144% / 0.001%, QcTc2d 4.712% / 0.001%, QcTc7d 4.983% / 0.003%. limp_STR_vs_BB: 1 cap hit, KcKd5c 0.596% / 0.056%. All others <= 0.5%.
- Preflop chunks to 48,000 iterations, moves 99 / 0.29 (stop at 0.3).
- RFI 10.4/12.3/15.2/19.8/26.1/40.6/35.1/62.0; largest move 4.68. Round 3 starts now.
- Elapsed since the run began (11 Dec 21:32 UTC): 224.2 h.

### 21 Dec, 08:40 UTC: postflop divergence flag (open, for REPORT)
- Solves with "resolved_after_divergence": 1 (first run diverged at 2000 iterations, re-solved): rake0_r4 5 solves (worst 0.88%), cap3_r1 12 (worst 1.23%), cap3_r2 2 (worst 0.87%), cap3_r3 2 (worst 3.13%: limp_STR_vs_BB AcKc3d, re-solve stopped at 570 iterations, still above 0.5%).
- Rounds rake0_r1..r3 and p3_r8 have none. Cap hits (srp_UTG1_vs_BB, 2000 iterations) are separate from these.
- Not fixed in this run. Re-solving them needs an engine change (divergence handling in streetsolver.c), so this is for the user to decide before the report.

### 21 Dec, 12:38 UTC: cap3 round 3 done
- Postflop pass 07:38 UTC (200 main + 25 limp_STR_vs_BB solves; 0 cap hits in the main job; worst 0.500%; the limp AcKc3d re-solve is the divergence case listed above).
- Preflop chunks to 51,000 iterations, moves 99 / 0.55 / 0.26 (stop at 0.3).
- RFI 10.9/12.6/15.9/20.1/22.7/40.5/36.0/64.6; largest move 3.44 (round 2: 4.68). Round 4 starts now.
- Elapsed since the run began (11 Dec 21:32 UTC): 231.1 h.

### 21 Dec, 14:03 UTC: divergence flag updated; limp spot change (open, for REPORT)
- cap3_r4 main job: 11 divergence re-solves (all srp_CO_vs_BTN, pot 15.5), worst 2.125% (JcJd6c), 1.578% (Jc4c2d), 1.492% (QcJcTd), 1.369% (Qc8c6d), 1.275% (Kc9c7d), 1.198% (Kc5c5d), 1.045% (Tc6c4d), 1.040% (Jc8c3d), 0.736% (Tc8c3d), 0.720% (Tc6d4h), 0.522% (KcKdJh). No cap hits.
- Running total of divergence re-solves: rake0_r4 5, cap3_r1 12, cap3_r2 2, cap3_r3 2, cap3_r4 11 = 32 (none in rake0_r1..r3 or the main loop).
- limp_STR_vs_BB: 25 solves in cap3_r3, 0 in cap3_r4 (empty range). Not yet explained; it was reached in rake0_r2, cap3_r2 and cap3_r3 but skipped from main-loop round 6 on. Likely the same unreached-spot effect as the main loop; to document.

### 21 Dec, 20:40 UTC: cap3 round 4 done (cap3 variant complete, 4 rounds)
- Postflop pass 14:00 UTC (175 main solves + limp follow-up: 0 solves, empty range in this round). No cap hits; 11 divergence re-solves (srp_CO_vs_BTN, see the open-flag entry above).
- Preflop chunks to 55,000 iterations: moves 99 / 1.20 / 0.90 / 0.16 (stop at 0.3). The round hit the 4-round cap before meeting the stability test.
- RFI 10.9/12.8/16.1/20.5/25.7/41.8/36.3/63.6; largest move 2.99 (round 3: 3.44).
- pct5 (round 1) started 20:40 UTC. Elapsed since the run began (11 Dec 21:32 UTC): 239.1 h.

### 22 Dec, 02:48 UTC: pct5 round 1 done (rake 5% / cap 5 bb)
- Postflop pass 21:56 UTC 21 Dec (275 main solves in 6 parts from helper 1; all four shares in). Limp follow-up limp_STR_vs_BB: 0 solves, empty range again.
- 3 cap hits at 2,000 iterations, all srp_UTG1_vs_BB: QcTd3h 4.666%/0.004%, QcTc2d 4.772%/0.001%, QcTc7d 5.044%/0.002% (second value shown). Other solves stayed below 0.671%.
- Preflop chunks to 46,000 iterations: moves 99 / 1.13 / 0.23 (the last chunk stops at 0.3).
- RFI 9.2/11.1/14.0/18.8/23.4/38.1/32.7/54.2; largest move vs. the previous state 7.78 (round 2 starts from this state).
- Elapsed since the run began (11 Dec 21:32 UTC): 245.2 h. (Corrected from 269.3 h; the earlier figure was counted from the wrong day.)
- Housekeeping: the pipeline had committed checkpoint binaries (about 292 MB over 20 commits) to git. From this commit `nlh9max_str_600bb/checkpoints/` is ignored and untracked; the files stay on disk. The earlier history still holds them; rewriting it would need a force-push, which the rules forbid, so that is left to you.

### 22 Dec, 18:05 UTC: pct5 round 2 done
- Postflop main job c56edc7b79d3 (all 100 flops, 275 solves in 10 parts). The container restart at 03:46 UTC was resumed by the helpers. 3 cap hits at 2,000 iterations, all srp_UTG1_vs_BB: QcTd3h, QcTc2d, QcTc7d (worst 4.922%, QcTc7d; the same spots as round 1). Skips: 8 (srp_BTN_vs_BB, srp_BTN_vs_SB, srp_CO_vs_BB, srp_SB_vs_BB, srp_UTG1_vs_BTN, limp_SB_vs_BB, 3bp_CO_vs_BTN, 3bp_SB_vs_BB). 3bp_HJ_vs_CO now has solves.
- Limp follow-up job 20fee74e4c5f (limp_STR_vs_BB, 25 solves, all flops): clean, worst 0.500%. This is the first round in which limp_STR_vs_BB has solves in the pct5 variant.
- Preflop chunks to 49,000 iterations: moves 99 / 0.37 / 0.28 (stop at 0.3). Two container restarts during the preflop solve resumed from the saved chunk.
- RFI 8.8/11.8/14.4/18.9/22.7/39.6/33.3/56.3; largest move vs. round 1: 2.13.
- Elapsed since the run began (11 Dec 21:32 UTC): 260.6 h.

### 23 Dec, 02:47 UTC: pct5 round 3 done
- Postflop main job c7a7b88c81ef (all 100 flops, 225 solves in 12 parts): 0 cap hits. Worst exploitability 0.500% (second value 0.499%). 10 skips: 3bp_CO_vs_BTN, 3bp_HJ_vs_CO, 3bp_SB_vs_BB, 3bp_UTG1_vs_BB, limp_SB_vs_BB, srp_BTN_vs_BB, srp_BTN_vs_SB, srp_SB_vs_BB, srp_UTG1_vs_BB, srp_UTG1_vs_BTN. Versus round 2: srp_UTG1_vs_BB, 3bp_HJ_vs_CO and 3bp_UTG1_vs_BB are newly skipped, and srp_CO_vs_BB now has solves.
- Limp follow-up job 4a44de286182 (limp_STR_vs_BB, 25 solves, all flops): clean, worst 0.500%.
- Preflop chunks to 52,000 iterations: moves 99 / 0.49 / 0.25 (stop at 0.3). Three container restarts during the preflop solve resumed from the saved chunk.
- RFI 9.2/11.9/15.8/18.8/25.0/38.2/35.4/58.1; largest move vs. round 2: 2.35.
- Elapsed since the run began (11 Dec 21:32 UTC): 269.2 h. (Corrected from 293.3 h.)

### 23 Dec, 10:28 UTC: pct5 round 4 done (round cap, 4 rounds; pct5 variant complete)
- Postflop main job 58d99eb61f26 (all 100 flops, 225 solves in 10 parts; helper 1 restarted at 02:53 UTC and the log has two runs, the solve count is 225). 0 cap hits. Worst exploitability 0.500% (second value 0.499%). The same 10 skips as round 3.
- Limp follow-up job 95ff933fefa7 (limp_STR_vs_BB): 0 solves; the range is empty this round, as in pct5 rounds 1 and 3. Round 2 was the only pct5 round in which it had solves.
- Preflop chunks to 55,000 iterations: moves 99 / 0.46 / 0.17 (the round stopped at the 4-round cap before the stability test). Several container restarts during the solve resumed from the saved chunk.
- RFI 9.0/11.7/16.4/19.8/24.5/38.3/36.2/59.3; largest move vs. round 3: 1.21.
- Elapsed since the run began (11 Dec 21:32 UTC): 276.9 h.
- Delivery started at 10:28 UTC (deliver_str.sh 4): full 100-flop postflop pass on the main run's final preflop (work2/p3_r8/pre), 275 solves across the four shares (job 00a360cde8a2).
