# Validation (section 5)

Preflop solution `work2/p3_r8/pre`, outputs in `.`.

## 1 Probability sums

- PASS raw strategies sum to 1 (< 1e-6): worst |sum - 1| = 1.19e-07
- PASS quantised percents sum to 100: worst deviation 0
- PASS quantisation within 5 points per action: worst |quantised - raw| = 3.33 points
- PASS decoded hand strings never exceed 100% (folds implied): 0 offenders

## 2 Round trip (independent decoder)

- PASS preflop: 100000 entries match the packer: worst frequency diff 0 points, worst EV diff 0 bb
- PASS postflop: 100000 entries match the packer

## 4 Hand sanity (frequencies in %)

| Spot | AA | KK | AKs | AKo | 22 | 87s | A5s | K9o | 72o |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| UTG1 RFI | r100 | r100 | r100 | r100 | fold | fold | fold | fold | fold |
| UTG2 RFI | r100 | r100 | r100 | r100 | fold | fold | fold | fold | fold |
| LJ RFI | r100 | r100 | r100 | r100 | fold | fold | fold | fold | fold |
| HJ RFI | r100 | r100 | r100 | r100 | fold | fold | r8 | fold | fold |
| CO RFI | r100 | r100 | r100 | r100 | fold | fold | r100 | fold | fold |
| BTN RFI | r100 | r100 | r100 | r100 | r9 | r100 | r100 | r65 | fold |
| SB RFI | r100 | r100 | r100 | r100 | r89 | r99 | r98 | r9 | r1 |
| BB RFI | r100 | r100 | r100 | r100 | r100 | r100 | r100 | r100 | fold |
| STR option vs BB limp | r100 | r100 | r100 | r100 | r100 | k1 r99 | r100 | k96 r4 | k69 r31 |
| BB vs BTN open | r100 | r100 | r100 | r100 | fold | fold | r100 | fold | fold |

## 3 Structure

- PASS RFI width increases UTG1 < UTG2 < LJ < HJ < CO < BTN: UTG1 9.1 < UTG2 12.0 < LJ 13.5 < HJ 16.7 < CO 21.4 < BTN 29.7
- PASS BB defends widest against BTN and SB: vs BTN 12.9, vs SB 17.9, vs CO 9.6, vs UTG1 4.3
- **FAIL** in position: 3-bet range narrower than the call range: BTN vs CO open: 3-bet 11.8, call 0.0; BTN vs UTG1 open: 3-bet 6.3, call 0.0; CO vs HJ open: 3-bet 9.5, call 0.0; HJ vs UTG1 open: 3-bet 6.0, call 0.0 - under this rake the in-position player 3-bets or folds (no flat range), so there is no call range for the 3-bets to be narrower than or polarised against
- **FAIL** in position: 3-bet range polarised (flats in the middle of the continuing range): not polarised: the continuing range is all 3-bets (linear 3-bet-or-fold)
- PASS 4-bet range narrower than the 3-bet range (% of all combos): BB 3-bet vs BTN 12.91, BTN 4-bet 7.14
- PASS 5-bet range narrower than the 3-bet range (% of all combos): BB 5-bet 5.13 vs BB 3-bet 12.91
- **FAIL** rake makes every non-blind RFI range tighter than the rake-free control: UTG1 9.1 vs 9.3, UTG2 12.0 vs 11.8, LJ 13.5 vs 14.1, HJ 16.7 vs 16.1, CO 21.4 vs 22.0, BTN 29.7 vs 27.1

## 5 Exploitability reached

- preflop: 33000 iterations, per seat (bb/100): STR 0.072, UTG1 0.008, UTG2 0.012, LJ 0.024, HJ 0.011, CO 0.028, BTN 0.038, SB 0.062, BB 0.049; worst 0.072 bb/100
- PASS preflop best response <= 1.0 bb/100 per seat: worst 0.072

| Spot | flops | median exploitability % of pot | worst | max iterations |
| --- | --- | --- | --- | --- |
| 3bp_BTN_vs_STR | 100 | 0.447 | 0.499 | 150 |
| 3bp_CO_vs_BTN | 100 | 0.464 | 0.499 | 230 |
| 3bp_HJ_vs_CO | 100 | 0.464 | 0.499 | 220 |
| 3bp_SB_vs_BB | 100 | 0.465 | 0.499 | 210 |
| 4bp_BTN_vs_BB | 100 | 0.397 | 0.498 | 90 |
| srp_BTN_vs_STR | 100 | 0.475 | 0.499 | 360 |
| srp_CO_vs_BB | 100 | 0.476 | 0.499 | 350 |
| srp_CO_vs_STR | 100 | 0.473 | 0.499 | 350 |
| srp_HJ_vs_BB | 100 | 0.474 | 0.499 | 410 |
| srp_UTG1_vs_BB | 100 | 0.472 | 0.500 | 430 |
- PASS postflop exploitability <= 0.5% of pot (or the iteration cap): worst 0.500% of pot

## 6 Test vectors

- test_vectors.json: 300 preflop and 300 postflop entries

**3 check(s) FAILED**

## 7 Loop and model checks

- **FAIL** payoff conservation (rake 0, R = 1, 300 iterations): sum of the 9 seats' EVs -0.0577 bb per hand (tolerance 0.02)
- **FAIL** convergence of converging loop `p3` (delivered): 8 rounds, largest RFI moves 1.53, 1.37, 1.27, 0.56, 0.74, 0.55, 0.29, 0.52
- **FAIL** convergence of `rake0`: 4 rounds, largest RFI moves 5.09, 4.61, 3.55, 1.50
- **FAIL** convergence of `cap3`: 4 rounds, largest RFI moves 1.53, 1.37, 1.27, 0.56
- **FAIL** convergence of `pct5`: 4 rounds, largest RFI moves 2.78, 2.31, 1.20, 1.08
  - 3bp_BTN_vs_BB BB: mean correction 1.046, buckets 1.08 / 1.04 / 1.06 / 1.03 / 1.00; realised share turn-end 0.497 river 0.516
  - 3bp_BTN_vs_BB BTN: mean correction 0.953, buckets 0.96 / 1.00 / 0.95 / 1.00 / 0.96; realised share turn-end 0.440 river 0.423
  - 3bp_CO_vs_BTN CO: mean correction 0.965, buckets 1.00 / 0.93 / 1.00 / 1.02 / 0.94; realised share turn-end 0.361 river 0.351
  - 3bp_CO_vs_BTN BTN: mean correction 1.025, buckets 1.03 / 1.07 / 1.04 / 1.00 / 1.00; realised share turn-end 0.539 river 0.548
  - 3bp_SB_vs_BB SB: mean correction 0.968, buckets 0.99 / 0.96 / 0.98 / 0.96 / 1.00; realised share turn-end 0.436 river 0.424
  - 3bp_SB_vs_BB BB: mean correction 1.034, buckets 1.02 / 1.08 / 1.04 / 1.04 / 0.99; realised share turn-end 0.472 river 0.484
  - srp_BTN_vs_STR STR: mean correction 0.950, buckets 1.01 / 0.98 / 0.82 / 0.99 / 1.04; realised share turn-end 0.385 river 0.368
  - srp_BTN_vs_STR BTN: mean correction 1.045, buckets 1.08 / 1.09 / 1.09 / 0.97 / 1.01; realised share turn-end 0.441 river 0.450
- river error on the root strategies: mean 18.5 points, worst node 77.0 points of frequency moved between the turn-end and the river solves (84 first decisions: OOP root and IP after a check); the stored strategies are turn-end solves
