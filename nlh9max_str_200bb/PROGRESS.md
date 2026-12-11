# Progress, NLH 9-max straddle 200bb

- 4 Dec: plan (../NLH_STRADDLE_PLAN.md); engine copied to ../nlh_straddle; stage 1 started: generalised preflop tree (mandatory 2bb straddle, limps, STR option, iso-raises): 346,431 nodes (212,103 decisions, 14,937 flop and 83,705 all-in terminals), 20 s to build; 14,224 4-bet nodes turned all-in by the 40% rule (e.g. 2.8 x 30bb = 84bb > 80bb).
- 4 Dec: preflop solver generalised (seat count and names from tree.txt); 50 iterations on 4 cores in 155 s (about 50 min per 1,000). Spot lines for the 20 straddle spots (limp_SB_vs_BB is structurally 3-way: the straddler checks its option for free). Stage 3 (fixed R, 4,000 iterations) started.
- 4 Dec: stage 2: rake unit tests pass; tree unit tests (posts, order, open/iso/3-bet/squeeze/4-bet sizes, 40% all-in rule) 16/16 pass. Multiway R: heads-up regression vs the best-placed opponent x 0.92 per extra player. flops.json and combos.json reused from the 8-handed build (flop clustering only).
- Stage 3 (fixed R, 4,000 iterations, 3 h 20 min on 4 cores): worst seat 0.037 bb/100. RFI UTG1 0.0 / UTG2 0.0 / LJ 13.9 / HJ 16.4 / CO 21.4 / BTN 29.4 / SB 23.5 / BB 14.1 (% of combos); UTG1 and UTG2 limp 13.3 / 12.3; STR raises 39.4% after a BB limp. Fixed R (0.85 OOP / 1.0 IP) only; the loop replaces it. 15 of 20 spots reached on these ranges (UTG1 never opens; BB never flats the SB open; limp SB vs BB is structurally 3-way).
- Postflop throughput (stage 3 ranges, 2 flops x 15 reached spots, turn-end, 1 thread each): 2,009 CPU-s per flop for all spots, of which limp_STR_vs_BB (pot 4.5, SPR 44, ~850 combos a side) 1,470 s (73%); every other spot 0.2-181 s. A 100-flop pass = 14.0 h on 4 cores (3.7 h without the limped pot). Loop round ~17 h with the preflop chunks, vs 9-12 h planned.
- Loop p3 started (prior none, max 8 rounds); the cheap spots run first, the limped pot last.
- Decision (user, Dec 5): no cuts. Every spot, the limped STR-vs-BB pot included, is solved on all 100 flops in every loop round and every rake variant; accepted estimate ~300 h for 200bb (vs 150-220 h planned).
- Dec 5 09:13: a container restart had stopped the loop after 11 solves (Dec 4 ~15:00); relaunched (resumes, finished solves kept). Safety check-ins every 3 h relaunch it after a restart.

- 2026-12-06 09:22 UTC: round 1 done (preflop 13,000 it, last chunk move 0.13; RFI UTG1..BB 10.3/11.7/13.2/15.9/21.9/30.0/30.1/59.1). Round 2 postflop pass done 07:49.
  River step: the river solves had no iteration cap (solver default 1,000; ~3.5 h each on 1 thread, ~84 h for 48 solves).
  Now capped at 400 iterations as in the earlier builds (config `river_maxit` 400, `river_threads` 2): ~53 min per solve, 2 at a time, ~21 h for the step.
  The two running solves restarted from iteration 0 (the checkpoint did not match after the thread change); ~1.5 h lost.
  Only 4 of the 6 configured river spots are reached in round 2: BB never flats a BTN open (0.2 combos) and BTN never flats a CO open (0.0); the river correction for those lines uses the nearest group.
- 2026-12-07 12:40 UTC: rounds 3-7 largest RFI moves 1.06 / 0.57 / 0.74 / 0.55 / 0.29 (round 7 is the first stable round); round 8 is the last (cap 8). Container restart at ~07:00 during round 6; loop resumed at 07:26 from the finished solves.
  `src/chain_str.sh` started: waits for work2/p3_last.txt, then runs the rake variants rake0 / cap3 / pct5 through pipeline3 (start = main loop's last round, at most 4 rounds each), then deliver_str.sh.

## Round 8 (last of main loop) — 2026-12-07 15:52 UTC
- Preflop 33000 it, RFI 9.1/12.0/13.5/16.7/21.4/29.7/32.5/58.5, largest RFI move 0.52 (CO).
- Stopped at the 8-round cap (threshold 0.5; round 7 was 0.29). Round-to-round noise ~0.5,
  so this is at the noise floor rather than a trend. Final preflop: work2/p3_r8/pre.
- chain_str.sh started the rake0 (rake-free control) variant from p3_r8 at 15:52.

## Rake variants — fix to the R regression (2026-12-07 19:30 UTC)
- rake0 (rake-free control) round 1 came out tighter than the raked solve everywhere (BB defend 47%
  vs 58.5%), the wrong direction. Cause: a variant's regression was refit on its own ~9 solved spots
  only (aggressor beta 0.26 vs 0.64 on the main loop's 17 pooled spots), so the shift was sample
  composition, not rake.
- Fix (pipeline3.merge_fits + rmodel): variants seed the regression with the main loop's fits, marked
  borrowed; rake is taken only from the variant's own solves (borrowed spots use the formula rake),
  and fitted rake is clamped at >= 0 (the rake-free fits showed small negative "rake" = fit noise).
- rake0 round 1 restarted from the R model step (its 100-flop solves kept); ~2 h of preflop lost.
  The old round-1 model is in work2/rake0_r1_old_rmodel/.
- 21:08 rake0 round 1 (fixed model): RFI 9.0/10.7/12.8/15.2/19.3/27.3/32.9/53.4. Checked: still tighter
  than raked, but now for a coherent reason. Net postflop shares rise ~20% for both sides without rake;
  the straddle (last to act, the game's real big blind) flats far more (vs BTN open 13.2% -> 37.5%,
  vs CO 10.8 -> 29.0, vs UTG1 3.9 -> 10.8) and callers vs 3-bets roughly double (CO vs BTN 3-bet
  12.5 -> 30.3). Openers face a stickier defender and tighten; the "BB" RFI column is BB's steal vs
  STR, which shrinks for the same reason. This is the expected rake effect, not a model artefact.

## rake0 (rake-free control) finished — 2026-12-09 01:35 UTC
- Rounds 2-4 largest RFI moves 4.61 / 3.55 / 1.50; stopped at the 4-round cap, not converged to 0.5.
- Final (round 4, 51000 it, worst exploitability 0.129 bb/100): RFI UTG1..BB 9.3/11.8/14.1/16.1/22.0/27.1/30.4/58.2
  (raked main loop: 9.1/12.0/13.5/16.7/21.4/29.7/32.5/58.5). SB swung 32.9 -> 28.3 -> 31.9 -> 30.4 between rounds.
- The 3bb-cap variant (cap3) started at 01:35 from p3_r8.

## cap3 (rake cap 3bb sensitivity) finished — 2026-12-10 01:50 UTC
- Rounds 1-4 largest RFI moves 1.53 / 1.37 / 1.27 / 0.56; stopped at the 4-round cap (just above the 0.5 threshold).
- Final (round 4, 45000 it): RFI UTG1..BB 9.9/11.7/14.1/17.0/22.1/27.8/32.4/58.7
  (main solve, cap 5bb: 9.1/12.0/13.5/16.7/21.4/29.7/32.5/58.5).
- Round 1 skipped limp_STR_vs_BB (unreached in the start ranges, as in every loop's round 1); rounds 2-4 solved it on all 100 flops.
- Container restarts at ~02:00, ~06:40, ~08:50 and ~22:05 UTC Dec 9; resumed each time from finished solves.
- The 5% rake variant (pct5) started at 01:50 from p3_r8.

## pct5 (5% rake sensitivity) finished — 2026-12-11 00:28 UTC
- Rounds 1-4 largest RFI moves 2.78 / 2.31 / 1.20 / 1.08; stopped at the 4-round cap, not converged to 0.5.
- Final (round 4, 46000 it, worst exploitability 0.111 bb/100): RFI UTG1..BB 9.3/11.9/14.1/16.7/21.8/28.1/31.6/59.5
  (main solve, 10%: 9.1/12.0/13.5/16.7/21.4/29.7/32.5/58.5; rake-free: 9.3/11.8/14.1/16.1/22.0/27.1/30.4/58.2).
- Round 1 skipped limp_STR_vs_BB (unreached); rounds 2-4 solved it on all 100 flops. Container restart ~22:35 UTC Dec 10, resumed.
- deliver_str.sh started at 00:28 (final postflop pass from p3_r8, packing, validation, rake report).
