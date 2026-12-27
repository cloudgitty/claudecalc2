# NLH 9-max, 600bb, straddle: report

Status: the delivered postflop solves are the original 1,100-solve set (11 spots x 100 flops, default DCFR alpha 1.5). Of these, 1,086 are at or below the 0.5% target and 14 are above it. An alpha 1.0 variant was also run on all 1,100 solves; it was not adopted (see Alternative solver run).

## Method
- Engine: `nlh_straddle/` (MCCFR preflop over 9 seats; discounted CFR postflop, heads-up tree with turn-end solves).
- Stack 600bb, rake 10% capped at 5bb (main). Variants: rake 0, cap 3bb, 5% capped at 5bb, each 4 rounds.
- Postflop: every reached spot solved on all 100 flops. Postflop solves run to turn-end; equity showdown at the end of the turn. A river correction (from reduced river solves, 12 flops) applies to: srp_BTN_vs_BB, srp_CO_vs_BTN, srp_BTN_vs_STR, 3bp_BTN_vs_BB, 3bp_CO_vs_BTN, 3bp_SB_vs_BB. Other spots use the modelled river as an equity showdown terminal.
- Postflop iteration cap 2,000 (target 0.5% of pot). Preflop stops when the largest RFI move between rounds is 0.5 or less, for 2 rounds in a row; otherwise at the round cap (8 main, 4 variants).

## Preflop results (RFI %, UTG1 / UTG2 / LJ / HJ / CO / BTN / SB / STR)
- Main, round 8 (final): 10.7 / 12.9 / 16.0 / 20.1 / 24.7 / 39.1 / 36.7 / 62.0. Round moves: 58.3, 1.87, 2.62, 2.21, 4.32, 1.46, 1.74, 1.31. Stability never met; ended at the 8-round cap.
- Rake 0, round 4: 8.2 / 11.5 / 15.4 / 20.6 / 23.0 / 37.3 / 36.5 / 59.5 (last move 4.27; round cap).
- Cap 3, round 4: 10.9 / 12.8 / 16.1 / 20.5 / 25.7 / 41.8 / 36.3 / 63.6 (last move 2.99; round cap).
- Pct 5%, round 4: 9.0 / 11.7 / 16.4 / 19.8 / 24.5 / 38.3 / 36.2 / 59.3 (last move 1.21; round cap).

## Stack-to-pot ratios
Measured in the delivery spot list (`work2/deliver/spots.txt`), 600bb stack:

| Spot | Pot (bb) | Stack (bb) | SPR |
|---|---|---|---|
| srp_BTN_vs_BB | 14.50 | 594.00 | 40.97 |
| srp_BTN_vs_SB | 15.00 | 594.00 | 39.60 |
| srp_BTN_vs_STR | 13.50 | 594.00 | 44.00 |
| srp_CO_vs_BTN | 15.50 | 594.00 | 38.32 |
| srp_CO_vs_BB | 14.50 | 594.00 | 40.97 |
| srp_CO_vs_STR | 13.50 | 594.00 | 44.00 |
| srp_HJ_vs_BB | 14.50 | 594.00 | 40.97 |
| srp_UTG1_vs_BB | 14.50 | 594.00 | 40.97 |
| srp_SB_vs_BB | 16.00 | 593.00 | 37.06 |
| srp_UTG1_vs_BTN | 15.50 | 594.00 | 38.32 |
| limp_STR_vs_BB | 4.50 | 598.00 | 132.89 |
| 3bp_BTN_vs_BB | 62.50 | 570.00 | 9.12 |
| 3bp_BTN_vs_STR | 61.50 | 570.00 | 9.27 |
| 3bp_CO_vs_BTN | 39.50 | 582.00 | 14.73 |
| 3bp_HJ_vs_CO | 39.50 | 582.00 | 14.73 |
| 3bp_UTG1_vs_BB | 62.50 | 570.00 | 9.12 |
| 3bp_SB_vs_BB | 44.00 | 579.00 | 13.16 |
| 4bp_BTN_vs_BB | 152.50 | 525.00 | 3.44 |
| 4bp_CO_vs_BTN | 104.30 | 549.60 | 5.27 |
| limp_SB_vs_BB | n/a | n/a | n/a (structurally 3-way, not heads-up; no SPR) |

## 40% 4-bet rule
Not counted. The main loop's solves recorded no firing in the logs I checked, but I have not verified this across the delivery pass. Treat the count as unmeasured.

## Spots solved only to the turn
All postflop spots are solved to the turn with an equity showdown at turn end. The river is a modelled terminal in every spot except the six that have the river correction listed above. Spots with an empty range (not reached in the preflop equilibrium) were skipped and are logged per round in the solve logs.

## Unconverged solves (postflop, above the 0.5% target)
Found on disk: 34 solves (the earlier count was 32; the list below is the scan result). Each is at the 2,000-iteration cap, or was re-solved after divergence and stopped above target.

| Source | Spot | Flop | Expl. % | Iterations | Re-solved after divergence |
|---|---|---|---|---|---|
| deliver | srp_UTG1_vs_BB | 010_Qc8d6h | 1.282 | 2000 | no |
| deliver | srp_UTG1_vs_BB | 048_QcTc6d | 4.848 | 2000 | no |
| deliver | srp_UTG1_vs_BB | 047_QcTc4d | 4.774 | 2000 | no |
| deliver | srp_UTG1_vs_BB | 056_QcTd6h | 5.362 | 2000 | no |
| deliver | srp_UTG1_vs_BB | 028_Qc7c3d | 2.246 | 2000 | no |
| deliver | srp_UTG1_vs_BB | 049_QcTd3h | 5.301 | 2000 | no |
| deliver | srp_UTG1_vs_BB | 020_Qc7d3h | 0.778 | 2000 | no |
| deliver | srp_CO_vs_BTN | 077_KcQc2d | 0.665 | 370 | yes |
| deliver | srp_CO_vs_BTN | 028_Qc7c3d | 0.909 | 440 | yes |
| deliver | srp_CO_vs_BTN | 029_Tc8c3d | 0.590 | 490 | yes |
| deliver | srp_CO_vs_BTN | 018_Qc8c6d | 0.861 | 400 | yes |
| deliver | srp_CO_vs_BTN | 067_Ac9d3h | 1.163 | 930 | yes |
| deliver | srp_CO_vs_BTN | 096_KcTc9c | 1.919 | 250 | yes |
| deliver | srp_CO_vs_BTN | 078_Qc8c4d | 0.732 | 430 | yes |
| pct5_r4 | srp_CO_vs_BB | 019_Tc6c4d | 0.888 | 200 | yes |
| rake0_r4 | limp_STR_vs_BB | 031_AcJd8h | 0.881 | 410 | yes |
| rake0_r4 | limp_STR_vs_BB | 000_AcJc8d | 0.870 | 450 | yes |
| rake0_r4 | srp_UTG1_vs_BTN | 061_Jc5c2d | 0.577 | 230 | yes |
| rake0_r4 | srp_UTG1_vs_BTN | 011_8c8d5h | 0.568 | 400 | yes |
| rake0_r4 | srp_UTG1_vs_BTN | 015_Jc4c2d | 0.545 | 210 | yes |
| cap3_r3 | limp_STR_vs_BB | 059_AcKc6d | 1.632 | 560 | yes |
| cap3_r3 | limp_STR_vs_BB | 073_AcKc3d | 3.126 | 570 | yes |
| cap3_r3 | limp_STR_vs_BB | 011_8c8d5h | 4.355 | 2000 | no |
| cap3_r4 | srp_CO_vs_BTN | 063_Jc8c3d | 1.040 | 380 | yes |
| cap3_r4 | srp_CO_vs_BTN | 009_JcJd6c | 2.125 | 250 | yes |
| cap3_r4 | srp_CO_vs_BTN | 053_Kc5c5d | 1.198 | 330 | yes |
| cap3_r4 | srp_CO_vs_BTN | 058_Tc6d4h | 0.720 | 280 | yes |
| cap3_r4 | srp_CO_vs_BTN | 029_Tc8c3d | 0.736 | 230 | yes |
| cap3_r4 | srp_CO_vs_BTN | 018_Qc8c6d | 1.369 | 290 | yes |
| cap3_r4 | srp_CO_vs_BTN | 075_Kc9c7d | 1.275 | 270 | yes |
| cap3_r4 | srp_CO_vs_BTN | 046_KcKdJh | 0.522 | 710 | yes |
| cap3_r4 | srp_CO_vs_BTN | 099_QcJcTd | 1.492 | 270 | yes |
| cap3_r4 | srp_CO_vs_BTN | 015_Jc4c2d | 1.578 | 270 | yes |
| cap3_r4 | srp_CO_vs_BTN | 019_Tc6c4d | 1.045 | 130 | yes |

The worst case (srp_UTG1_vs_BB, QcTd6h, 5.362%) is the same family seen in every round. The divergence re-solve was not run; a reproduction (srp_CO_vs_BTN, JcJd6c, cap 3) showed the diverge-then-return-to-best behaviour is inside the solver's own iteration, not a bad input.

## Validation (`validation.md`)
4 checks failed:
- In position, the 3-bet range is narrower than the call range (e.g. BTN vs CO: 3-bet 12.0%, call 0.0%).
- The 3-bet range is not polarised; it is all 3-bets.
- The rake check fails at HJ: 20.1% with rake against 20.6% without.
- Postflop exploitability above 0.5%: worst 5.362% of pot (the unconverged family above).
Passes: strategy sums, quantisation, packer match, RFI width ordering, BB defence ordering, 4- and 5-bet widths, preflop best response (worst 0.091 bb/100).

## Resources
- Wall clock: 11 Dec 21:32 UTC to 26 Dec 17:10 UTC, about 355.6 h (limit 410 h).
- CPU-hours (from solve timings on disk, a lower bound): delivery pass 19.0 h; pct5 round 4 25.5 h. Other rounds' timings were not summed.
- File sizes: `postflop/` 1.2 MB; `preflop.json` 160 KB; `preflop_ev.bin` 68 KB; `test_vectors.json` 124 KB. The working folder `work2/` is about 41 GB and is not in git.
- Checkpoints: about 292 MB were committed to git in earlier rounds (20 commits). They are untracked now, but the history still holds them. Removing them needs a force-push, which was not done. Your call.

## Open items
- 32 (now {len(ufl)} on disk) unconverged solves reported as they are.
- 40% 4-bet count not measured.
- Helpers' `xfer600-*` branches (`xfer600-jobs`, `xfer600-s1`, `xfer600-s2`, `xfer600-s3`, `xfer600-test`) must be deleted by hand.

## Alternative solver run (alpha 1.0), not delivered
- Setting: DCFR alpha 1.0 (default 1.5), everything else as the main run. Scratch build only; the parameter is not exposed in the committed `src/tools/postflop.c`.
- Result on all 1,100 solves: 1,065 at or below 0.5%, against 1,086 for the delivered set. The worst solve fell from 5.362% to 2.677%.
- 29 solves that were at or below 0.5% under the delivered set are now above it, almost all in srp_CO_vs_BTN (and a few in srp_UTG1_vs_BB). Per-solve results are in the scratch run folder work2/altC_full/.
- CPU-hours for the alpha 1.0 run: 36.5 h (solver timings on disk).
- Decision: keep the delivered set. Mixing the two settings would make the delivery internally inconsistent.
- Container restarts stopped the run four times; each time it resumed from finished solves.

## Corrections
- The delivery pass covers 1,100 solves (11 spots x 100 flops). An earlier line in this report and in PROGRESS.md said 275; 275 was the count the final delivery pass ran fresh, the rest came from earlier runs.
- Checkpointing does not change results (checked on one spot). A scratch build of the solver gave a different trajectory from the production binary with identical settings, so the divergence is sensitive to rounding. Treat single-spot comparisons with caution.

## Final decision: delivered set kept (option 2)
The delivered postflop set (1,100 solves, default DCFR alpha 1.5, gamma 2) is final. The 14 solves listed below are above the 0.5% target and are reported as unconverged. They are not re-solved.

| Spot | Flop | Expl. % (worse side) | Iterations | Re-solved after divergence |
|---|---|---|---|---|
| srp_CO_vs_BTN | 018 Qc8c6d | 0.861 | 400 | yes |
| srp_CO_vs_BTN | 028 Qc7c3d | 0.909 | 440 | yes |
| srp_CO_vs_BTN | 029 Tc8c3d | 0.590 | 490 | yes |
| srp_CO_vs_BTN | 067 Ac9d3h | 1.163 | 930 | yes |
| srp_CO_vs_BTN | 077 KcQc2d | 0.665 | 370 | yes |
| srp_CO_vs_BTN | 078 Qc8c4d | 0.732 | 430 | yes |
| srp_CO_vs_BTN | 096 KcTc9c | 1.919 | 250 | yes |
| srp_UTG1_vs_BB | 010 Qc8d6h | 1.282 | 2000 | no |
| srp_UTG1_vs_BB | 020 Qc7d3h | 0.778 | 2000 | no |
| srp_UTG1_vs_BB | 028 Qc7c3d | 2.246 | 2000 | no |
| srp_UTG1_vs_BB | 047 QcTc4d | 4.774 | 2000 | no |
| srp_UTG1_vs_BB | 048 QcTc6d | 4.848 | 2000 | no |
| srp_UTG1_vs_BB | 049 QcTd3h | 5.301 | 2000 | no |
| srp_UTG1_vs_BB | 056 QcTd6h | 5.362 | 2000 | no |

## Variant grid on the 14 unconverged solves (not adopted)
Same tree, 2,000-iteration cap. Count of solves at or below 0.5%, out of 14:
- Delivered (alpha 1.5, gamma 2): 0
- gamma 1.0: 5
- alpha 1.0, gamma 1.0: 6
- alpha 1.0, gamma 3.0: 8, but several solves that were fine in the delivered set get worse (e.g. 0.86% to 2.4%)

No setting dominates, so none was adopted.

## Not finished
- 40% 4-bet firing count: not measured.
- Turn-only spot list: see the Method section; the river correction covers six spots.
- Solver-precision (float vs double) test: not done; it would need a code change and a full re-run.
