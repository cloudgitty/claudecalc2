# Effect of the rake (output C)

Widths are % of all 1,326 combos. Every column is a full re-solve of the same tree,
same sizes and same iteration count; only the rake parameters differ.

| Measure | rake 10% / 5bb | rake 0 (control) | cap 3bb | rake 5% |
| --- | --- | --- | --- | --- |
| RFI UTG | 11.8 | 13.2 | 12.6 | 11.6 |
| RFI UTG1 | 14.3 | 15.7 | 16.0 | 13.9 |
| RFI LJ | 18.1 | 20.2 | 19.4 | 17.0 |
| RFI HJ | 23.4 | 24.8 | 26.8 | 21.4 |
| RFI CO | 34.4 | 32.3 | 36.1 | 33.2 |
| RFI BTN | 42.5 | 40.8 | 41.5 | 42.4 |
| RFI SB | 50.2 | 30.3 | 50.0 | 45.4 |
| SB limp | 1.2 | 32.2 | 3.4 | 2.3 |
| BB vs BTN open: call | 2.9 | 18.4 | 2.0 | 10.0 |
| BB vs BTN open: 3-bet | 19.6 | 17.9 | 22.3 | 18.5 |
| BB vs SB open: call | 31.7 | 53.2 | 33.4 | 39.4 |
| BB vs SB open: 3-bet | 13.8 | 10.2 | 13.3 | 12.0 |
| BB vs CO open: call | 1.2 | 18.7 | 6.3 | 9.9 |
| BB vs CO open: 3-bet | 13.7 | 10.7 | 13.9 | 12.8 |
| BB vs UTG open: call | 0.2 | 1.4 | 0.4 | 0.3 |
| BB vs UTG open: 3-bet | 6.5 | 6.9 | 7.2 | 6.6 |
| BTN vs BB 3-bet: call | 0.0 | 0.0 | 0.0 | 3.1 |
| BTN vs BB 3-bet: 4-bet | 24.3 | 24.3 | 24.3 | 22.8 |

## Overall

- rake 10% / 5bb: sum of the 7 RFI widths 194.8 points (UTG 11.8 ... BTN 42.5), SB limp 1.2
- rake 0 (control): sum of the 7 RFI widths 177.3 points (UTG 13.2 ... BTN 40.8), SB limp 32.2
- cap 3bb: sum of the 7 RFI widths 202.5 points (UTG 12.6 ... BTN 41.5), SB limp 3.4
- rake 5%: sum of the 7 RFI widths 184.9 points (UTG 11.6 ... BTN 42.4), SB limp 2.3
- rake 10%/5bb against the rake-free control: RFI change per seat UTG -1.3, UTG1 -1.4, LJ -2.1, HJ -1.4, CO +2.1, BTN +1.7, SB +19.9
