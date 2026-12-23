# Effect of the rake (output C)

Widths are % of all 1,326 combos. Every column is a full re-solve of the same tree,
same sizes and same iteration count; only the rake parameters differ.

| Measure | rake 10% / 5bb | rake 0 (control) | cap 3bb | rake 5% |
| --- | --- | --- | --- | --- |
| RFI UTG1 | 10.7 | 8.2 | 10.9 | 9.0 |
| RFI UTG2 | 12.9 | 11.5 | 12.8 | 11.7 |
| RFI LJ | 16.0 | 15.4 | 16.1 | 16.4 |
| RFI HJ | 20.1 | 20.6 | 20.5 | 19.8 |
| RFI CO | 24.7 | 23.0 | 25.7 | 24.5 |
| RFI BTN | 39.1 | 37.3 | 41.8 | 38.3 |
| RFI SB | 36.7 | 36.5 | 36.3 | 36.2 |
| RFI BB | 62.0 | 59.5 | 63.6 | 59.3 |
| limp UTG1 | 0.1 | 3.6 | 0.3 | 1.7 |
| limp UTG2 | 0.0 | 1.8 | 0.0 | 0.7 |
| limp LJ | 0.1 | 0.7 | 0.0 | 0.0 |
| limp HJ | 0.0 | 0.3 | 0.0 | 1.4 |
| limp CO | 0.0 | 3.1 | 0.1 | 0.8 |
| limp BTN | 0.0 | 3.3 | 0.2 | 1.3 |
| limp SB | 0.0 | 0.1 | 0.0 | 0.0 |
| STR option vs BB limp: raise | 48.1 | 58.5 | 50.1 | 49.4 |
| BB vs BTN open: call | 0.0 | 0.0 | 0.0 | 0.0 |
| BB vs BTN open: 3-bet | 12.4 | 11.2 | 11.4 | 11.8 |
| BB vs SB open: call | 0.0 | 0.0 | 0.0 | 0.0 |
| BB vs SB open: 3-bet | 16.0 | 14.1 | 14.6 | 14.9 |
| BB vs CO open: call | 0.0 | 0.0 | 0.1 | 0.0 |
| BB vs CO open: 3-bet | 9.2 | 8.7 | 9.0 | 8.5 |
| BB vs UTG1 open: call | 0.5 | 0.0 | 0.0 | 0.0 |
| BB vs UTG1 open: 3-bet | 4.5 | 4.5 | 4.6 | 4.6 |
| STR vs BTN open: call | 16.1 | 46.3 | 22.9 | 25.8 |
| STR vs BTN open: 3-bet | 11.4 | 9.9 | 10.7 | 10.9 |
| BTN vs CO open: call | 0.0 | 2.0 | 0.0 | 0.1 |
| BTN vs CO open: 3-bet | 12.0 | 11.9 | 13.1 | 13.2 |
| BTN vs BB 3-bet: call | 0.9 | 9.0 | 6.8 | 6.4 |
| BTN vs BB 3-bet: 4-bet | 19.3 | 16.7 | 17.1 | 17.0 |

| Postflop measure | rake 10% / 5bb | rake 0 (control) | cap 3bb | rake 5% |
| --- | --- | --- | --- | --- |
| 3bp_BTN_vs_BB c-bet % (preflop raiser), dry AcJc8d | 16.2 | 25.0 | 21.6 | 16.6 |
| 3bp_BTN_vs_BB c-bet % (preflop raiser), wet 9c7c6d | 45.7 | 3.8 | 4.8 | 2.9 |
| 3bp_BTN_vs_STR c-bet % (preflop raiser), dry AcJc8d | 2.4 | 4.9 | 24.8 | 7.0 |
| 3bp_BTN_vs_STR c-bet % (preflop raiser), wet 9c7c6d | 44.3 | 67.0 | 57.9 | 60.8 |
| srp_BTN_vs_STR c-bet % (preflop raiser), dry AcJc8d | 35.7 | 44.3 | 32.8 | 36.3 |
| srp_BTN_vs_STR c-bet % (preflop raiser), wet 9c7c6d | 53.5 | 52.2 | 49.3 | 54.7 |
| srp_CO_vs_BB c-bet % (preflop raiser), dry AcJc8d | - | - | - | 78.3 |
| srp_CO_vs_BB c-bet % (preflop raiser), wet 9c7c6d | - | - | - | 39.6 |

## Overall

- rake 10% / 5bb: sum of the 8 RFI widths 222.1 points (UTG1 10.7 ... BTN 39.1), SB limp 0.0
- rake 0 (control): sum of the 8 RFI widths 212.0 points (UTG1 8.2 ... BTN 37.3), SB limp 0.1
- cap 3bb: sum of the 8 RFI widths 227.6 points (UTG1 10.9 ... BTN 41.8), SB limp 0.0
- rake 5%: sum of the 8 RFI widths 215.2 points (UTG1 9.0 ... BTN 38.3), SB limp 0.0
- rake 10%/5bb against the rake-free control: RFI change per seat UTG1 +2.5, UTG2 +1.4, LJ +0.6, HJ -0.4, CO +1.7, BTN +1.8, SB +0.2
