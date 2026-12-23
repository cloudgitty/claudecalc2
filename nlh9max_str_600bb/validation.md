# Validation (section 5)

Preflop solution `work2/p3_r8/pre`, outputs in `.`.

## 1 Probability sums

- PASS raw strategies sum to 1 (< 1e-6): worst |sum - 1| = 1.19e-07
- PASS quantised percents sum to 100: worst deviation 0
- PASS quantisation within 5 points per action: worst |quantised - raw| = 3.33 points
- PASS decoded hand strings never exceed 100% (folds implied): 0 offenders

## 2 Round trip (independent decoder)

- PASS preflop: 100000 entries match the packer: worst frequency diff 0 points, worst EV diff 0 bb
- PASS postflop: 100001 entries match the packer

## 4 Hand sanity (frequencies in %)

| Spot | AA | KK | AKs | AKo | 22 | 87s | A5s | K9o | 72o |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| UTG1 RFI | r100 | c1 r99 | c2 r98 | r100 | fold | fold | fold | fold | fold |
| UTG2 RFI | r100 | r100 | r100 | r100 | fold | fold | fold | fold | fold |
| LJ RFI | r100 | r100 | r100 | r100 | fold | fold | fold | fold | fold |
| HJ RFI | r100 | r100 | r100 | r100 | r100 | fold | r51 | fold | fold |
| CO RFI | r100 | r100 | r100 | r100 | r100 | r100 | r100 | r0 | fold |
| BTN RFI | r100 | r100 | r100 | r100 | r97 | r100 | r100 | r61 | fold |
| SB RFI | r100 | r100 | r100 | r100 | r100 | r83 | r100 | r100 | fold |
| BB RFI | r100 | r100 | r100 | r100 | r100 | r100 | r100 | r100 | fold |
| STR option vs BB limp | r100 | r100 | k6 r94 | k8 r92 | k1 r99 | k6 r94 | k58 r42 | k73 r27 | k93 r7 |
| BB vs BTN open | r100 | r100 | r100 | r100 | fold | fold | r85 | fold | fold |

## 3 Structure

- PASS RFI width increases UTG1 < UTG2 < LJ < HJ < CO < BTN: UTG1 10.7 < UTG2 12.9 < LJ 16.0 < HJ 20.1 < CO 24.7 < BTN 39.1
- PASS BB defends widest against BTN and SB: vs BTN 12.4, vs SB 16.0, vs CO 9.2, vs UTG1 5.0
- **FAIL** in position: 3-bet range narrower than the call range: BTN vs CO open: 3-bet 12.0, call 0.0; BTN vs UTG1 open: 3-bet 5.7, call 0.0; CO vs HJ open: 3-bet 8.7, call 0.0; HJ vs UTG1 open: 3-bet 5.7, call 0.0 - under this rake the in-position player 3-bets or folds (no flat range), so there is no call range for the 3-bets to be narrower than or polarised against
- **FAIL** in position: 3-bet range polarised (flats in the middle of the continuing range): not polarised: the continuing range is all 3-bets (linear 3-bet-or-fold)
- PASS 4-bet range narrower than the 3-bet range (% of all combos): BB 3-bet vs BTN 12.42, BTN 4-bet 7.53
- PASS 5-bet range narrower than the 3-bet range (% of all combos): BB 5-bet 3.45 vs BB 3-bet 12.42
- **FAIL** rake makes every non-blind RFI range tighter than the rake-free control: UTG1 10.7 vs 8.2, UTG2 12.9 vs 11.5, LJ 16.0 vs 15.4, HJ 20.1 vs 20.6, CO 24.7 vs 23.0, BTN 39.1 vs 37.3

## 5 Exploitability reached

- preflop: 43000 iterations, per seat (bb/100): STR 0.091, UTG1 0.028, UTG2 0.048, LJ 0.036, HJ 0.051, CO 0.091, BTN 0.089, SB 0.050, BB 0.082; worst 0.091 bb/100
- PASS preflop best response <= 1.0 bb/100 per seat: worst 0.091

| Spot | flops | median exploitability % of pot | worst | max iterations |
| --- | --- | --- | --- | --- |
| 3bp_BTN_vs_BB | 100 | 0.472 | 0.499 | 320 |
| 3bp_BTN_vs_STR | 100 | 0.476 | 0.500 | 380 |
| 3bp_CO_vs_BTN | 100 | 0.477 | 0.500 | 340 |
| 3bp_UTG1_vs_BB | 100 | 0.475 | 0.500 | 320 |
| 4bp_BTN_vs_BB | 100 | 0.452 | 0.499 | 160 |
| 4bp_CO_vs_BTN | 100 | 0.468 | 0.500 | 230 |
| srp_BTN_vs_STR | 100 | 0.489 | 0.500 | 530 |
| srp_CO_vs_BTN | 100 | 0.490 | 1.919 | 1160 |
| srp_CO_vs_STR | 100 | 0.487 | 0.500 | 580 |
| srp_HJ_vs_BB | 100 | 0.490 | 0.500 | 730 |
| srp_UTG1_vs_BB | 100 | 0.484 | 5.362 | 2000 |
- **FAIL** postflop exploitability <= 0.5% of pot (or the iteration cap): worst 5.362% of pot

## 6 Test vectors

- test_vectors.json: 300 preflop and 300 postflop entries

**4 check(s) FAILED**
