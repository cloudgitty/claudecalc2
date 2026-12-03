# Validation (section 5)

Preflop solution `work2/p3_r10/pre`, outputs in `.`.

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
| UTG RFI | r100 | r100 | r100 | r100 | fold | fold | r25 | fold | fold |
| UTG1 RFI | r100 | r100 | r100 | r100 | fold | fold | r54 | r1 | fold |
| LJ RFI | r100 | r100 | r100 | r100 | fold | fold | r45 | r6 | fold |
| HJ RFI | r100 | r100 | r100 | r100 | r1 | r39 | r1 | r1 | r1 |
| CO RFI | r100 | r100 | r100 | r100 | r80 | r11 | r74 | r31 | r6 |
| BTN RFI | r100 | r100 | r100 | r100 | r100 | r90 | r100 | r59 | r69 |
| SB RFI | r100 | r100 | r100 | r100 | r100 | fold | r100 | r77 | fold |
| BB vs BTN open | r100 | r100 | r100 | r100 | fold | fold | fold | fold | fold |

## 3 Structure

- PASS RFI width increases UTG < UTG1 < LJ < HJ < CO < BTN: UTG 9.2 < UTG1 10.3 < LJ 15.0 < HJ 22.1 < CO 26.8 < BTN 66.4
- PASS BB defends widest against BTN and SB: vs BTN 19.2, vs SB 43.6, vs CO 9.9, vs UTG 3.6
- **FAIL** in position: 3-bet range narrower than the call range: BTN vs CO open: 3-bet 19.6, call 0.0; CO vs HJ open: 3-bet 11.8, call 0.0; BTN vs UTG open: 3-bet 6.6, call 0.0; HJ vs UTG open: 3-bet 6.7, call 0.2 - under this rake the in-position player 3-bets or folds (no flat range), so there is no call range for the 3-bets to be narrower than or polarised against
- **FAIL** in position: 3-bet range polarised (flats in the middle of the continuing range): not polarised: the continuing range is all 3-bets (linear 3-bet-or-fold)
- PASS 4-bet range narrower than the 3-bet range (% of all combos): BB 3-bet vs BTN 19.15, BTN 4-bet 8.16
- PASS 5-bet range narrower than the 3-bet range (% of all combos): BB 5-bet 6.69 vs BB 3-bet 19.15
- **FAIL** rake makes every non-blind RFI range tighter than the rake-free control: UTG 9.2 vs 9.2, UTG1 10.3 vs 10.2, LJ 15.0 vs 13.0, HJ 22.1 vs 16.8, CO 26.8 vs 31.4, BTN 66.4 vs 72.4

## 5 Exploitability reached

- preflop: 52000 iterations, per seat (bb/100): UTG 0.023, UTG1 0.016, LJ 0.016, HJ 0.027, CO 0.029, BTN 0.033, SB 0.041, BB 0.030; worst 0.041 bb/100
- PASS preflop best response <= 1.0 bb/100 per seat: worst 0.041

| Spot | flops | median exploitability % of pot | worst | max iterations |
| --- | --- | --- | --- | --- |
| 3bp_BTN_vs_BB | 100 | 0.469 | 0.498 | 240 |
| 3bp_HJ_vs_CO | 100 | 0.477 | 0.499 | 450 |
| 3bp_UTG_vs_BB | 100 | 0.472 | 0.499 | 310 |
| 4bp_CO_vs_BTN | 100 | 0.460 | 0.499 | 190 |
| srp_SB_vs_BB | 100 | 0.486 | 0.500 | 470 |
- PASS postflop exploitability <= 0.5% of pot (or the iteration cap): worst 0.500% of pot

## 6 Test vectors

- test_vectors.json: 300 preflop and 300 postflop entries

**3 check(s) FAILED**

## 7 Improvement-plan checks

- **FAIL** payoff conservation (rake 0, R = 1, 300 iterations): sum of the 8 seats' EVs -0.0222 bb per hand (tolerance 0.02; the original model gave +0.066 at 100bb)
- **FAIL** convergence of converging loop `p3` (delivered): 10 rounds, largest RFI moves 5.82, 3.85, 1.43, 2.65, 1.44, 0.94, 2.04, 0.72, 1.36, 1.80
- **FAIL** convergence of `rake0` (from the round checkpoints; earlier run): 9 rounds, largest RFI moves 7.27, 5.17, 5.05, 4.27, 2.89, 2.56, 1.83, 1.79, 0.55
- **FAIL** convergence of `cap3` (from the round checkpoints; earlier run): 9 rounds, largest RFI moves 7.94, 4.07, 3.92, 0.64, 1.75, 1.53, 2.99, 1.03, 1.24
- **FAIL** convergence of `pct5` (from the round checkpoints; earlier run): 9 rounds, largest RFI moves 9.80, 1.62, 4.34, 1.30, 3.12, 4.67, 0.78, 2.66, 1.68
  - EV change of each seat's RFI strategy between the loop's rounds (bb/100):

```
round     UTG    UTG1      LJ      HJ      CO     BTN      SB   (bb/100: EV of round k's RFI minus round k-1's, both against round k's opponents)
r2     0.078   0.087   0.003   0.005   0.006   0.223   0.150
r3     0.005   0.025   0.001  -0.003   0.014   0.042   0.078
r4     0.002   0.002   0.005   0.030   0.004   0.046   0.155
r5     0.003   0.003   0.003   0.013   0.002   0.041   0.123
r6     0.001   0.002   0.001   0.002   0.003   0.048   0.232
r7     0.001   0.003   0.001   0.007   0.000   0.055   0.120
r8     0.001   0.002   0.001   0.007   0.001   0.053   0.195
r9     0.001   0.004   0.000   0.007   0.005   0.072   0.028
r10    0.001   0.005   0.000   0.010   0.002   0.044   0.166
```
  - 3bp_CO_vs_BTN CO: mean correction 0.872, buckets 1.01 / 0.82 / 0.78 / 0.87 / 0.83; realised share turn-end 0.458 river 0.401
  - 3bp_CO_vs_BTN BTN: mean correction 1.163, buckets 1.21 / 1.32 / 1.13 / 1.09 / 1.11; realised share turn-end 0.417 river 0.471
  - srp_BTN_vs_BB BB: mean correction 0.830, buckets 0.74 / 0.74 / 0.99 / 0.92 / 0.84; realised share turn-end 0.377 river 0.307
  - srp_BTN_vs_BB BTN: mean correction 1.171, buckets 1.27 / 1.39 / 1.01 / 1.07 / 1.09; realised share turn-end 0.440 river 0.477
