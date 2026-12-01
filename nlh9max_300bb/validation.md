# Validation (section 5)

Preflop solution `work2/polish2/pre`, outputs in `.`.

## 1 Probability sums

- PASS raw strategies sum to 1 (< 1e-6): worst |sum - 1| = 1.19e-07
- PASS quantised percents sum to 100: worst deviation 0
- PASS quantisation within 5 points per action: worst |quantised - raw| = 3.33 points
- PASS decoded hand strings never exceed 100% (folds implied): 0 offenders

## 2 Round trip (independent decoder)

- PASS preflop: 100000 entries match the packer: worst frequency diff 0 points, worst EV diff 0 bb
- PASS postflop: 100005 entries match the packer

## 4 Hand sanity (frequencies in %)

| Spot | AA | KK | AKs | AKo | 22 | 87s | A5s | K9o | 72o |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| UTG RFI | r100 | r100 | r100 | r100 | r4 | r1 | r4 | r2 | r1 |
| UTG1 RFI | r100 | r100 | r100 | r100 | r3 | fold | fold | fold | fold |
| LJ RFI | r100 | r100 | r100 | r100 | fold | fold | r21 | fold | fold |
| HJ RFI | r100 | r100 | r100 | r100 | fold | fold | r42 | r5 | fold |
| CO RFI | r100 | r100 | r100 | r100 | r11 | r59 | r96 | r99 | fold |
| BTN RFI | r100 | r100 | r100 | r100 | r88 | r98 | r70 | r86 | r2 |
| SB RFI | r100 | r100 | r100 | c1 r99 | c2 | r100 | r100 | r100 | fold |
| BB vs BTN open | r100 | r100 | r100 | r100 | r70 | r2 | r100 | r2 | r2 |

## 3 Structure

- PASS RFI width increases UTG < UTG1 < LJ < HJ < CO < BTN: UTG 11.8 < UTG1 14.3 < LJ 18.1 < HJ 23.4 < CO 34.4 < BTN 42.5
- PASS BB defends widest against BTN and SB: vs BTN 22.5, vs SB 45.5, vs CO 14.8, vs UTG 6.7
- **FAIL** in position: 3-bet range narrower than the call range: BTN vs CO open: 3-bet 8.9, call 0.0; CO vs HJ open: 3-bet 7.2, call 0.4; BTN vs UTG open: 3-bet 5.8, call 0.0; HJ vs UTG open: 3-bet 5.1, call 0.0 - under this rake the in-position player 3-bets or folds (no flat range), so there is no call range for the 3-bets to be narrower than or polarised against
- **FAIL** in position: 3-bet range polarised (flats in the middle of the continuing range): not polarised: the continuing range is all 3-bets (linear 3-bet-or-fold)
- PASS 4-bet range narrower than the 3-bet range (% of all combos): BB 3-bet vs BTN 19.56, BTN 4-bet 10.35
- PASS 5-bet range narrower than the 3-bet range (% of all combos): BB 5-bet 5.50 vs BB 3-bet 19.56
- **FAIL** rake makes every non-blind RFI range tighter than the rake-free control: UTG 11.8 vs 13.2, UTG1 14.3 vs 15.7, LJ 18.1 vs 20.2, HJ 23.4 vs 24.8, CO 34.4 vs 32.3, BTN 42.5 vs 40.8

## 5 Exploitability reached

- preflop: 25000 iterations, per seat (bb/100): UTG 0.057, UTG1 0.047, LJ 0.065, HJ 0.072, CO 0.080, BTN 0.099, SB 0.114, BB 0.098; worst 0.114 bb/100
- PASS preflop best response <= 1.0 bb/100 per seat: worst 0.114

| Spot | flops | median exploitability % of pot | worst | max iterations |
| --- | --- | --- | --- | --- |
| 3bp_BTN_vs_BB | 100 | 0.463 | 0.500 | 390 |
| 3bp_CO_vs_BTN | 100 | 0.476 | 0.500 | 360 |
| 3bp_HJ_vs_CO | 100 | 0.474 | 0.500 | 370 |
| 3bp_SB_vs_BB | 100 | 0.476 | 0.500 | 320 |
| 3bp_UTG_vs_BB | 100 | 0.478 | 0.500 | 360 |
| 4bp_BTN_vs_BB | 100 | 0.461 | 0.499 | 180 |
| 4bp_CO_vs_BTN | 100 | 0.467 | 0.498 | 240 |
| srp_BTN_vs_BB | 100 | 0.490 | 0.500 | 630 |
| srp_BTN_vs_SB | 100 | 0.483 | 0.500 | 670 |
| srp_CO_vs_BB | 100 | 0.493 | 0.500 | 900 |
| srp_CO_vs_BTN | 100 | 0.489 | 0.499 | 810 |
| srp_HJ_vs_BB | 100 | 0.489 | 0.500 | 800 |
| srp_SB_vs_BB | 100 | 0.489 | 0.500 | 480 |
| srp_UTG_vs_BB | 100 | 0.491 | 0.500 | 830 |
| srp_UTG_vs_BTN | 100 | 0.486 | 2.745 | 910 |
- **FAIL** postflop exploitability <= 0.5% of pot (or the iteration cap): worst 2.745% of pot

## 6 Test vectors

- test_vectors.json: 300 preflop and 300 postflop entries

**4 check(s) FAILED**

## 7 Improvement-plan checks

- **FAIL** payoff conservation (rake 0, R = 1, 300 iterations): sum of the 8 seats' EVs -0.0231 bb per hand (tolerance 0.02; the original model gave +0.066 at 100bb)
- **FAIL** convergence of `main`: 10 rounds, largest RFI moves 23.21, 12.12, 2.35, 7.66, 1.41, 5.72, 2.06, 3.30, 1.58, 4.05
- **FAIL** convergence of `rake0`: 10 rounds, largest RFI moves 34.61, 3.32, 14.23, 4.17, 5.34, 3.43, 2.50, 2.13, 2.98, 1.43
- **FAIL** convergence of `cap3`: 10 rounds, largest RFI moves 18.26, 8.30, 9.78, 6.97, 3.45, 3.13, 1.25, 0.47, 1.41, 0.87
- **FAIL** convergence of `pct5`: 10 rounds, largest RFI moves 28.32, 9.57, 12.46, 1.08, 2.39, 4.01, 1.14, 2.78, 2.91, 1.41
  - 3bp_BTN_vs_BB BB: mean correction 1.134, buckets 1.15 / 1.16 / 1.15 / 1.18 / 1.06; realised share turn-end 0.490 river 0.550
  - 3bp_BTN_vs_BB BTN: mean correction 0.830, buckets 0.99 / 0.75 / 0.84 / 0.76 / 1.01; realised share turn-end 0.401 river 0.339
  - 3bp_CO_vs_BTN CO: mean correction 1.010, buckets 1.24 / 0.95 / 0.98 / 0.84 / 1.13; realised share turn-end 0.432 river 0.434
  - 3bp_CO_vs_BTN BTN: mean correction 0.960, buckets 0.87 / 1.00 / 1.15 / 0.87 / 0.95; realised share turn-end 0.433 river 0.427
  - srp_BTN_vs_BB BB: mean correction 0.837, buckets 0.83 / 0.79 / 0.78 / 0.93 / 0.92; realised share turn-end 0.347 river 0.288
  - srp_BTN_vs_BB BTN: mean correction 1.121, buckets 1.20 / 1.23 / 1.03 / 1.07 / 1.07; realised share turn-end 0.464 river 0.491
  - srp_SB_vs_BB SB: mean correction 0.965, buckets 0.90 / 1.09 / 0.84 / 0.94 / 1.02; realised share turn-end 0.435 river 0.412
  - srp_SB_vs_BB BB: mean correction 1.039, buckets 1.08 / 0.98 / 1.02 / 1.01 / 1.11; realised share turn-end 0.368 river 0.374
