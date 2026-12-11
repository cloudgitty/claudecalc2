# Effect of the rake (output C)

Widths are % of all 1,326 combos. Every column is a full re-solve of the same tree,
same sizes and same iteration count; only the rake parameters differ.

| Measure | rake 10% / 5bb | rake 0 (control) | cap 3bb | rake 5% |
| --- | --- | --- | --- | --- |
| RFI UTG1 | 9.1 | 9.3 | 9.9 | 9.3 |
| RFI UTG2 | 12.0 | 11.8 | 11.7 | 11.9 |
| RFI LJ | 13.5 | 14.1 | 14.1 | 14.1 |
| RFI HJ | 16.7 | 16.1 | 17.0 | 16.7 |
| RFI CO | 21.4 | 22.0 | 22.1 | 21.8 |
| RFI BTN | 29.7 | 27.1 | 27.8 | 28.1 |
| RFI SB | 32.5 | 30.4 | 32.4 | 31.6 |
| RFI BB | 58.5 | 58.2 | 58.7 | 59.5 |
| limp UTG1 | 1.3 | 1.9 | 1.5 | 2.5 |
| limp UTG2 | 0.1 | 0.6 | 0.4 | 0.0 |
| limp LJ | 0.0 | 0.1 | 0.0 | 0.1 |
| limp HJ | 0.0 | 1.1 | 0.7 | 0.7 |
| limp CO | 0.0 | 0.0 | 0.0 | 0.0 |
| limp BTN | 0.0 | 0.0 | 0.0 | 0.0 |
| limp SB | 0.0 | 3.9 | 0.0 | 0.8 |
| STR option vs BB limp: raise | 58.9 | 68.2 | 66.5 | 65.9 |
| BB vs BTN open: call | 0.0 | 0.0 | 0.0 | 0.0 |
| BB vs BTN open: 3-bet | 12.9 | 13.1 | 14.3 | 13.9 |
| BB vs SB open: call | 0.0 | 0.0 | 0.0 | 0.0 |
| BB vs SB open: 3-bet | 17.9 | 18.4 | 17.6 | 17.9 |
| BB vs CO open: call | 0.7 | 7.9 | 0.0 | 0.0 |
| BB vs CO open: 3-bet | 8.9 | 8.2 | 8.9 | 8.6 |
| BB vs UTG1 open: call | 0.1 | 0.0 | 0.0 | 0.0 |
| BB vs UTG1 open: 3-bet | 4.3 | 4.8 | 4.2 | 4.1 |
| STR vs BTN open: call | 13.2 | 38.1 | 14.3 | 19.4 |
| STR vs BTN open: 3-bet | 10.7 | 8.7 | 9.5 | 9.5 |
| BTN vs CO open: call | 0.0 | 0.0 | 0.0 | 0.0 |
| BTN vs CO open: 3-bet | 11.8 | 10.6 | 11.7 | 12.0 |
| BTN vs BB 3-bet: call | 0.0 | 0.0 | 0.0 | 0.0 |
| BTN vs BB 3-bet: 4-bet | 24.1 | 24.3 | 24.1 | 24.2 |

| Postflop measure | rake 10% / 5bb | rake 0 (control) | cap 3bb | rake 5% |
| --- | --- | --- | --- | --- |
| 3bp_BTN_vs_STR c-bet % (preflop raiser), dry AcJc8d | 0.7 | 1.9 | 7.8 | 0.4 |
| 3bp_BTN_vs_STR c-bet % (preflop raiser), wet 9c7c6d | 45.5 | 59.1 | 59.2 | 55.8 |
| srp_BTN_vs_STR c-bet % (preflop raiser), dry AcJc8d | 38.8 | 50.0 | 39.1 | 41.5 |
| srp_BTN_vs_STR c-bet % (preflop raiser), wet 9c7c6d | 66.8 | 58.4 | 64.0 | 74.8 |
| srp_CO_vs_BB c-bet % (preflop raiser), dry AcJc8d | 38.0 | 45.3 | 72.6 | 73.0 |
| srp_CO_vs_BB c-bet % (preflop raiser), wet 9c7c6d | 22.4 | 53.4 | 49.7 | 55.5 |

## Overall

- rake 10% / 5bb: sum of the 8 RFI widths 193.3 points (UTG1 9.1 ... BTN 29.7), SB limp 0.0
- rake 0 (control): sum of the 8 RFI widths 189.0 points (UTG1 9.3 ... BTN 27.1), SB limp 3.9
- cap 3bb: sum of the 8 RFI widths 193.7 points (UTG1 9.9 ... BTN 27.8), SB limp 0.0
- rake 5%: sum of the 8 RFI widths 192.9 points (UTG1 9.3 ... BTN 28.1), SB limp 0.8
- rake 10%/5bb against the rake-free control: RFI change per seat UTG1 -0.1, UTG2 +0.2, LJ -0.6, HJ +0.5, CO -0.7, BTN +2.6, SB +2.1
