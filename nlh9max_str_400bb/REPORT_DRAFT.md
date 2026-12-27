# NLH 9-max, 400bb, mandatory 2bb UTG straddle, high-rake live cash: approximate equilibrium strategies (DRAFT)

**Status: draft, not final.** The pct5 rake variant has not finished (see section 4). Preflop did not
converge in the main run or in either finished rake variant (see section 3). This report must be
read with those caveats.

**What this is.** The same method as the 200bb build (`../nlh9max_str_200bb/REPORT.md`): an approximate
equilibrium of an *abstracted* game. Preflop: all 9 seats solved together with a payoff model for
postflop play (R factors measured from postflop solves). Postflop: heads-up on 100 flops per spot,
to the end of the turn, equity showdown at the turn end, river correction on sampled flops.
Parameters are in `config.json`; the section 1 values below must match it.

Logs: `PROGRESS.md`, `PROGRESS3.md` (one line per loop round), `validation.md` (pending),
`rake_report.md` (pending, rake variants).

## 1. Game and parameters

- Seats STR (straddler, UTG seat), UTG1, UTG2, LJ, HJ, CO, BTN, SB, BB. Posts SB 0.5, BB 1,
  STR 2 (mandatory, live), no ante.
- **Stacks 400bb.** Rake 10% of the pot, cap 5bb, no flop no drop, from every awarded postflop pot,
  never preflop.
- Bet sizes and the 40%-of-stack all-in rule follow the 200bb build (same tree code, stack changed).
  The stack-dependent all-in thresholds differ at 400bb; check `config.json` before publishing.

## 2. Method

As in the 200bb report, section 2: tree and equity, preflop vector CFR (discounted CFR, 169 classes,
9 seats), R fitted from postflop solves with a regression fallback for unsolved terminals, the
converging loop (`src/pipeline3.py`, RFI move <= 0.5 twice in a row, cap 8 main rounds, 4 per
variant), the postflop heads-up CFR (target exploitability 0.5% of pot), and the river correction.

Rake variants (helpers, `HELPER.md`): **rake0** (no rake, control) and **cap3** (rake 10% capped at
3bb), each run the same loop with its own 4-round cap. **pct5** (5% rake, cap 5) is pending.

## 3. Results

### 3.1 Preflop: did it converge?

**No, in none of the runs.** Largest RFI move per round (percentage points):

| Run | Rounds | Round moves (largest RFI move) | Status |
| --- | --- | --- | --- |
| Main, rake 10% / cap 5bb (delivered) | 8 (cap) | 1.31, 1.58, 0.51, 0.63, 0.74, 0.79 (rounds 3–8) | Hit the 8-round cap. Last move 0.79. Not converged. |
| rake0 (control) | 4 (cap) | 10.88, 5.39, 2.41, 1.82 | Hit the 4-round cap. Not converged. |
| cap3 (rake 10%, cap 3bb) | 4 (cap) | 6.56, 2.05, 0.90, 0.96 | Hit the 4-round cap. Not converged. |
| pct5 (rake 5%, cap 5bb) | pending | pending | pending |

The main run's final preflop used 39,000 iterations. Round 8's largest move was 0.79, above the 0.5
threshold. The 99.0 value in the chunk log is the first-chunk sentinel of each round
(`src/pipeline3.py` line 94), not a divergence.

### 3.2 Preflop RFI widths (% of 1,326 combos)

| Run | UTG1 | UTG2 | LJ | HJ | CO | BTN | SB | BB |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Main, rake 10% / 5bb (delivered; final round) | 10.6 | 12.9 | 16.5 | 21.3 | 22.2 | 32.5 | 37.7 | 66.9 |
| rake0 (control; final round) | 9.5 | 12.8 | 14.6 | 20.0 | 21.3 | 30.2 | 35.5 | 63.8 |
| cap3 (final round) | 9.1 | 12.3 | 15.0 | 20.5 | 22.9 | 34.0 | 35.4 | 62.2 |
| pct5 | pending | pending | pending | pending | pending | pending | pending | pending |

Because no run converged, the widths above are the last round's values, not a fixed point. The spread
between the three runs (for example BB 62.2–66.9) is a rough measure of how much the answer still
moves between rounds.

### 3.3 Exploitability

**Not yet found in the logs.** The preflop worst-case best response for the 400bb run has not been
extracted. Until it is, the report cannot state a preflop exploitability figure.

### 3.4 Postflop

The postflop delivery pass on the final main-run ranges is complete (`work2/deliver`, 1300 of 1300
solves finished; `solves.log` ends "0 solves to run"). Each spot was solved on 100 flops.

## 4. Pending before this is final

1. **pct5 variant.** The fresh helper (`session_01Xh1SLF78mGRFeuZBUmMqTs`) is in round 1 preflop
   (3000 iterations at last check). Its hand-back goes to `handback/pct5/`; the chain then collects
   and delivers. Fill in section 3.1 and 3.2 for pct5.
2. **Exploitability.** Extract the preflop worst best-response figure for the main run and state it
   in section 3.3.
3. **Validation and rake report.** Produce `validation.md` (section 5 checks) and `rake_report.md`
   from the 200bb templates.
4. **Zip.** Build the 400bb zip after the chain's final delivery step.

## 5. Caveats

- Preflop is not converged in any run. Results are the last round's values, which move between rounds
  by 0.5–0.8 points in the main run.
- The model is abstracted: postflop is solved to the end of the turn, with a river correction
  measured on sampled flops (see the 200bb report, section 2).
- Rake variants are controls for the rake effect. They are not separate deliverables.
