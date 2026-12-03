- p3 round 1: RFI 8.5/10.6/13.7/17.3/25.0/63.4/29.8; largest move 5.82; preflop 4000 it (last chunk move 0.14); |R raw - R used| median 0.061, p95 0.240
- p3 round 2: RFI 8.3/9.8/13.1/17.3/25.8/67.3/28.6; largest move 3.85; preflop 6000 it (last chunk move 0.07); |R raw - R used| median 0.068, p95 0.228
- p3 round 3: RFI 8.6/9.3/12.2/17.7/24.3/68.7/28.1; largest move 1.43; preflop 5000 it (last chunk move 0.13); |R raw - R used| median 0.087, p95 0.422
- p3 round 4: RFI 8.7/9.9/13.7/19.7/25.3/66.0/27.8; largest move 2.65; preflop 4000 it (last chunk move 0.13); |R raw - R used| median 0.127, p95 0.374
- p3 round 5: RFI 9.1/10.2/14.1/21.1/25.2/64.6/28.8; largest move 1.44; preflop 5000 it (last chunk move 0.07); |R raw - R used| median 0.076, p95 0.225
- p3 round 6: RFI 9.2/10.2/14.1/21.8/25.7/65.4/29.8; largest move 0.94; preflop 7000 it (last chunk move 0.36); |R raw - R used| median 0.069, p95 0.185
- p3 round 7: RFI 9.2/10.4/14.2/21.8/25.7/63.3/30.7; largest move 2.04; preflop 4000 it (last chunk move 0.14); |R raw - R used| median 0.106, p95 0.284
- p3 round 8: RFI 9.2/10.3/14.6/22.5/26.0/63.2/30.0; largest move 0.72; preflop 3000 it (last chunk move 0.17); |R raw - R used| median 0.156, p95 0.483
- p3 round 9: RFI 9.2/10.3/15.0/22.9/26.0/64.6/30.7; largest move 1.36; preflop 2000 it (last chunk move 0.17); |R raw - R used| median 0.132, p95 0.425
- p3 round 10: RFI 9.2/10.3/15.0/22.1/26.8/66.4/30.7; largest move 1.80; preflop 4000 it (last chunk move 0.18); |R raw - R used| median 0.124, p95 0.385

Loop ended at the 10-round cap (2 Dec 18:00 – 3 Dec 14:53): the 0.5-point width rule was not met (last moves 0.72, 1.36, 1.80, all BTN/CO/SB).
EV change of each seat's RFI strategy between rounds (work2/ev_moves.txt):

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
