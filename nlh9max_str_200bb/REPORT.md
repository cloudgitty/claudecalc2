# NLH 9-max, 200bb, mandatory 2bb UTG straddle, high-rake live cash: approximate equilibrium strategies

**What this is.** An approximate equilibrium of an *abstracted* game, not an exact solution of
no-limit hold'em 9-max. The preflop game (all 9 seats at once) is solved with a payoff model for
the postflop play (realisation factors R measured from postflop solves). The postflop game is
solved heads-up on 100 flops per spot, to the end of the turn, with an equity showdown at the end of
the turn and a river correction measured on a sample of full river solves. Every abstraction is
stated below with the error measured for it. This is a complete run at 200bb with the straddle:
**nothing was reused from the 100bb, 200bb or 300bb non-straddle builds** except the flop clustering
(`flops.json`, which does not depend on stack or seats) and the fixed `combos.json` enumeration.

Logs: `PROGRESS.md` (stage log, decisions and incidents), `PROGRESS3.md` (one line per loop round),
`validation.md` (section 5 checks, full output), `rake_report.md` (output C).
Code: `src/` (the engine `nlh_straddle/src` plus the C solvers; build with `make`).

## 1. Game and parameters (`config.json`)

- Seats STR (straddler, in the UTG seat), UTG1, UTG2, LJ, HJ, CO, BTN, SB, BB. Posts SB 0.5, BB 1,
  STR 2 (mandatory, live), no ante. Preflop order UTG1 ... BB, then STR last (it has the option).
  Postflop order SB, BB, STR, UTG1 ... BTN; "in position" is judged with that order everywhere.
- Stacks 200bb. Rake 10% of the pot, cap 5bb, no flop no drop, taken from every awarded postflop
  pot (all-ins included), never preflop.
- Sizes exactly as given: **"3x" was read as 3x the straddle**: opens to 6bb (SB 7bb); 3-bet 3x
  the open IP (18bb), 5x OOP (30bb, blinds count as OOP); squeeze +1x (4x IP / 6x OOP, flat +1x
  whatever the number of callers); **iso-raise over limpers 4x the straddle (8bb) IP, 5x (10bb)
  OOP** (my choice, as asked); 4-bet 2.5x IP / 2.8x OOP, all-in when it reaches 40% of the
  stack (80bb); 5-bet all-in. Postflop 33 / 66 / 125% bets, raises 2.5x or all-in, flop donk 33%
  only; every non-river node that would put more than 60% of the remaining stack in also has the
  all-in option.
- **40% 4-bet rule.** In the preflop tree 14,224 of the 4-bet nodes become all-in, all of them OOP
  4-bets over a 30bb OOP 3-bet or a squeeze (2.8 x 30 = 84bb >= 80bb). The two 4-bet spots the
  prompt names are *not* affected at these sizes: BTN 4-bets 2.5 x 30 = 75bb vs BB, CO 4-bets
  2.8 x 18 = 50.4bb vs BTN. In the delivered tree the reached 4-bet pots (4bp_BTN_vs_BB, SPR 0.8)
  are sized 4-bets, not the 40% all-in.
- Choices where the prompt is silent (defaults): at most 2 limpers before an iso-raise; 3-way flops
  allowed (multiway level 1), 4+-way flops not in the tree; cold 4-bets allowed; the straddler may
  raise its option after limps (iso size 5x OOP); limp_SB_vs_BB is structurally 3-way (the
  straddler checks its option for free), so it has no heads-up postflop solve.

## 2. Method

1. **Tree and equity** (stage 1): preflop tree of 346,431 nodes (212,103 decisions, 14,937 flop
   terminals, 83,705 all-in terminals); exact 169 x 169 all-in equities with card removal.
2. **Preflop solver** (`src/preflop.c`): full-tree vector CFR (discounted CFR) over 169 classes and
   9 seats on 4 cores, average strategy output, exact best response per seat with the same payoff
   model. Card removal between the players in the pot; opponents independent of each other.
3. **Payoff at flop terminals**: share = R(h) x equity of the pot net of the expected rake. R per
   hand class and terminal is measured from the postflop solves (`src/fit_r.py`); terminals that
   are not solved spots use a regression of R on [constant, in position, aggressor, log SPR] per
   hand-strength bucket fitted to the solved spots; 3-way pots use the heads-up value against the
   best-placed opponent x 0.92 (additive 3-way equity model). Expected rake per terminal comes
   from the solves (clamped to [0, cap]).
4. **Converging loop** (`src/pipeline3.py`): preflop solve -> ranges at the 20 postflop spots ->
   100-flop postflop pass on every reached spot -> refit R -> preflop again, until the RFI widths
   move <= 0.5 points two rounds in a row (cap 8 rounds; variants 4 rounds). R is the average of the
   rounds' raw fits.
5. **Postflop solver** (`src/tools/postflop.c`, own code): heads-up CFR on the full bet tree,
   flop+turn, equity showdown at the end of the turn (with rake), target exploitability 0.5% of the
   pot. A river step solves 48 sampled flops to the river (400 iterations) and corrects R by
   group (`work2/river/corr.txt`).
6. **Delivery**: the final postflop pass on the final ranges (`work2/deliver`), packing, section 5
   validation, the rake report.

**No cuts.** Every spot, including the expensive limped STR-vs-BB pot (pot 4.5bb, SPR 44, ~1,000
combos a side; 73% of the postflop cost), was solved on all 100 flops in every round where it was
reached, in the main loop and in every rake variant (your decision of Dec 5, "accept ~300 h").
Flop count stays 100 (floor 30); no spot dropped, no river-detail cut beyond the turn-end model
the prompt allows.

## 3. Results

### Preflop (final: `work2/p3_r8/pre`, 33,000 iterations)

RFI widths (% of 1,326 combos; the "BB" column is BB's raise when folded to it, i.e. its steal
against the straddler, who acts last), from `rake_report.md`:

| Run | UTG1 | UTG2 | LJ | HJ | CO | BTN | SB | BB |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| rake 10% / 5bb (delivered) | 9.1 | 12.0 | 13.5 | 16.7 | 21.4 | 29.7 | 32.5 | 58.5 |
| rake 0 (control) | 9.3 | 11.8 | 14.1 | 16.1 | 22.0 | 27.1 | 30.4 | 58.2 |
| cap 3bb | 9.9 | 11.7 | 14.1 | 17.0 | 22.1 | 27.8 | 32.4 | 58.7 |
| rake 5% | 9.3 | 11.9 | 14.1 | 16.7 | 21.8 | 28.1 | 31.6 | 59.5 |

Other widths of the delivered solve: STR raises 58.9% of its option after a BB limp; BB 3-bets
12.9% vs a BTN open and 17.9% vs an SB open and never flats either; the straddler flats 13.2% and
3-bets 10.7% vs a BTN open; BTN 4-bets 24.1% of its opening range vs a BB 3-bet and never flats.
Limping is almost absent under rake (UTG1 1.3%, everybody else <= 0.1%).

Worst preflop best response at the end (target 1.0 bb/100 per seat): 0.072 bb/100 (STR) in the
delivered solve; 0.129 (rake 0), 0.124 (cap 3bb), 0.111 (rake 5%) in the variants.

### Postflop spots

Pot, stack and SPR at the flop come from the preflop sizes (`work2/deliver/spots.txt`): single-raised
pots 13.5-16bb, stack 193-194, **SPR 12-14.4**; IP 3-bet pots 39.5bb, SPR 4.6; OOP 3-bet pots
61.5-62.5bb, SPR 2.7; SB vs BB 3-bet 44bb, SPR 4.1; 4-bet pots BTN vs BB 152.5bb (SPR 0.8) and CO vs
BTN 104.3bb (SPR 1.4); limped STR vs BB 4.5bb, SPR 44. (The prompt's guide values of 15-20 / 5 / 3.5
/ 1-1.5 are for opens without the straddle's dead money; these are the recomputed ones.)

**Reached in the final equilibrium, 100 flops each (10 files):** srp_BTN_vs_STR, srp_CO_vs_BB,
srp_CO_vs_STR, srp_HJ_vs_BB, srp_UTG1_vs_BB, 3bp_BTN_vs_STR, 3bp_CO_vs_BTN, 3bp_HJ_vs_CO,
3bp_SB_vs_BB, 4bp_BTN_vs_BB.

**Not reached (file present, `"reached": false`, 0 flops; 10 files):** under this rake the
equilibrium has no flatting range for them: BB never flats BTN or SB opens (3-bet or fold); BTN
never flats a CO or UTG1 open; SB is 3-bet-or-fold vs BB; BTN never flats a BB 3-bet (4-bet or
fold); BB never limps (so limp_STR_vs_BB is unreached in the final ranges, although it was reached
and solved on 100 flops in the loop rounds and the rake variants where its ranges were non-empty);
UTG1 vs BB 3-bet and CO vs BTN 4-bet pots get no call. limp_SB_vs_BB is structurally 3-way.

R by pot type (realised share / equity, rake on; `work2/p3_r8/fit.txt`, all 100 flops, every
solve <= 0.5% of the pot): single-raised OOP 0.47-0.86, IP 1.10-1.93; 3-bet OOP 0.74-1.03, IP
0.90-1.17; 4-bet BB 0.76, BTN 1.14. Expected rake: 2.1-2.7bb in single-raised pots (15-18% of
the pot), 4.5-4.8bb in 3-bet pots (8-12%), 2.5bb in the BTN-vs-BB 4-bet pot (1.6%, most of it
goes all-in or folds).

### Rake effect (output C; details in `rake_report.md`)

- **Rake widens the late opens and the SB** against the rake-free control (BTN +2.6, SB +2.1
  points) and leaves UTG1-CO within +-0.7. The section 5 expectation "rake makes every non-blind
  range tighter" **fails** here, for a reason the solve makes explicit: without rake the
  straddler (the game's real big blind, closing the action) flats far more (vs a BTN open 13.2% ->
  38.1%; BB flats a CO open 0.7% -> 7.9%), so openers face stickier defenders and open tighter;
  with rake, defenders go 3-bet-or-fold and the opens widen. The same direction held in every
  round of the control run and was checked against a model artefact (`PROGRESS.md`, "Rake
  variants - fix to the R regression").
- Rake removes limping almost entirely (SB limp 3.9% -> 0.0%, HJ 1.1% -> 0.0%).
- Cap 3bb and rake 5% sit between the two, closer to the 10% / 5bb run, as expected: the cap
  binds only in 3-bet and bigger pots, and 5% halves the single-raised-pot rake.
- C-bet (preflop raiser's bet frequency at its first flop decision, range-weighted): BTN vs STR
  single-raised, dry AcJc8d 38.8% with rake vs 50.0% without; wet 9c7c6d 66.8% vs 58.4%. BTN vs STR
  3-bet pot dry 0.7% vs 1.9%, wet 45.5% vs 59.1%. The BTN-vs-BB spots the prompt names are unreached
  (see above), so the report uses BTN vs STR (the straddler is the BTN's main defender) and CO vs BB
  (BB range only 22 live combos, noisy).

## 4. Weak points (largest first) and the errors measured

1. **Loop not converged to the 0.5-point rule.** The main loop stopped at its 8-round cap with
   moves 1.53, 1.37, 1.27, 0.56, 0.74, 0.55, 0.29, 0.52 (one stable round, then 0.52); the
   round-to-round noise is ~0.5 points, so RFI widths carry about +-0.5 points of loop noise.
   The rake variants stopped at their 4-round cap: rake 0 1.50, cap 3bb 0.56, rake 5% 1.08 in the
   last round; differences between runs smaller than ~1-1.5 points (rake 0 SB swung 32.9 -> 28.3 ->
   31.9 -> 30.4) are not significant.
2. **R model**: 17 of 14,937 flop terminals are solved spots; the rest (14,136) use the regression
   (fit rmse 0.04-0.11 per spot) and 784 multiway terminals use x 0.92 per extra player. 3-way pots
   (limps, cold calls, squeezes) have no postflop solve at all.
3. **Turn-end model**: stored postflop strategies are flop+turn solves with an equity showdown at
   the end of the turn. On 48 river-solved flops the root strategies moved by 18.5 points on
   average (worst node 77 points) between the turn-end and river solves; R moves by 3-5% (corrected
   by group). River solves capped at 400 iterations; 4 of the 6 configured river spots were reached.
4. **Payoff conservation**: with rake 0 and R = 1, the 9 seats' EVs sum to -0.058 bb per hand
   (tolerance 0.02; the 8-handed builds gave -0.022). Cause: opponents are treated as independent
   for card removal; in 3-way terminals the three players' estimates of the terminal probability
   differ and are only rescaled to their mean. This is a bias of the payoff model, ~0.06 bb per
   hand against a 0.34 bb per hand rake.
5. **Half of the configured spots are unreached** under the equilibrium (section 3). Their files
   are present with `"reached": false`.
6. **Sparse postflop coverage**: 100 flops of the 1,755, by clustering; 4 root decisions stored per
   flop.

## 5. Validation (section 5; full output in `validation.md`)

- PASS raw strategies sum to 1 (< 1e-6): worst |sum - 1| = 1.19e-07
- PASS quantised percents sum to 100: worst deviation 0
- PASS quantisation within 5 points per action: worst |quantised - raw| = 3.33 points
- PASS decoded hand strings never exceed 100% (folds implied): 0 offenders
- PASS preflop: 100000 entries match the packer: worst frequency diff 0 points, worst EV diff 0 bb
- PASS postflop: 100000 entries match the packer
- PASS RFI width increases UTG1 < UTG2 < LJ < HJ < CO < BTN: UTG1 9.1 < UTG2 12.0 < LJ 13.5 < HJ 16.7 < CO 21.4 < BTN 29.7
- PASS BB defends widest against BTN and SB: vs BTN 12.9, vs SB 17.9, vs CO 9.6, vs UTG1 4.3
- **FAIL** in position: 3-bet range narrower than the call range: BTN vs CO open: 3-bet 11.8, call 0.0; BTN vs UTG1 open: 3-bet 6.3, call 0.0; CO vs HJ open: 3-bet 9.5, call 0.0; HJ vs UTG1 open: 3-bet 6.0, call 0.0 - under this rake the in-position player 3-bets or folds (no flat range), so there is no call range for the 3-bets to be narrower than or polarised against
- **FAIL** in position: 3-bet range polarised (flats in the middle of the continuing range): not polarised: the continuing range is all 3-bets (linear 3-bet-or-fold)
- PASS 4-bet range narrower than the 3-bet range (% of all combos): BB 3-bet vs BTN 12.91, BTN 4-bet 7.14
- PASS 5-bet range narrower than the 3-bet range (% of all combos): BB 5-bet 5.13 vs BB 3-bet 12.91
- **FAIL** rake makes every non-blind RFI range tighter than the rake-free control: UTG1 9.1 vs 9.3, UTG2 12.0 vs 11.8, LJ 13.5 vs 14.1, HJ 16.7 vs 16.1, CO 21.4 vs 22.0, BTN 29.7 vs 27.1  (explained in section 3, "Rake effect")
- PASS preflop best response <= 1.0 bb/100 per seat: worst 0.072
- PASS postflop exploitability <= 0.5% of pot (or the iteration cap): worst 0.500% of pot
- **FAIL** payoff conservation (rake 0, R = 1, 300 iterations): sum of the 9 seats' EVs -0.0577 bb per hand (tolerance 0.02)  (weak point 4)
- **FAIL** convergence of converging loop `p3` (delivered): 8 rounds, largest RFI moves 1.53, 1.37, 1.27, 0.56, 0.74, 0.55, 0.29, 0.52  (weak point 1)
- **FAIL** convergence of `rake0`: 4 rounds, largest RFI moves 5.09, 4.61, 3.55, 1.50  (weak point 1)
- **FAIL** convergence of `cap3`: 4 rounds, largest RFI moves 1.53, 1.37, 1.27, 0.56  (weak point 1)
- **FAIL** convergence of `pct5`: 4 rounds, largest RFI moves 2.78, 2.31, 1.20, 1.08  (weak point 1)
- Hand sanity table (AA ... 72o in the 8 RFI spots, the straddler's option and BB vs BTN): `validation.md` section 4.
- Sensitivity (cap 3bb, rake 5%) and the rake-free control: full re-solves through the same loop, `rake_report.md`.

## 6. Licences

All solver code is my own (C and Python in `src/`); numpy (BSD) is the only library used. No GPL
solver code was copied. No equity or evaluator library: equities are enumerated exactly by
`src/tools/equity.c` (3-way: `src/tools/eq3.c`).

## 7. Results, sizes and commands

**Outputs** (total 1.46 MB, under the 15 MB target):

| File | Size |
| --- | --- |
| `preflop.json` (214 records, reach > 0.1%) | 169,219 bytes |
| `preflop_ev.bin` (214 x 169 float16) | 72,332 bytes |
| `postflop/*.bin.gz` (20 files, 10 with 100 flops) | 1,029,169 bytes |
| `test_vectors.json` (300 + 300) | 123,457 bytes |
| `rake_report.md` | 2,743 bytes |
| `validation.md` | 5,494 bytes |
| `flops.json` | 35,184 bytes |
| `combos.json` | 18,062 bytes |

**Compute.** Wall clock: 2026-12-04 11:03 UTC to 2026-12-11 02:16 UTC, about 159 hours,
on a 4-core container. About 18 hours of that the container was down (a restart on Dec 4 at ~15:00
was found and relaunched on Dec 5 at 09:13); 8 further restarts (Dec 7-10) were resumed from the finished
solves within ~1-3 h. CPU: postflop solves 280 core-hours (25,197 solves: 8 loop rounds, 3 x 4
variant rounds, the delivery pass), river solves ~14 core-hours (2 threads each), preflop ~240
core-hours (74 chunks of 1,000 iterations x 4 cores, ~50 minutes each), equity table and tree <1
core-hour: **about 535 core-hours in total** (estimate from the solve logs).

**Output formats.** Identical to the earlier builds (same `combos.json` enumeration):
- `preflop.json`: `{"records": [{"id", "path", "hero", "actions", "reach", "node", "hands"}]}`,
  one record per decision node with reach > 0.1%. `id` is `<hero>:open` or
  `<hero>:vs_<voluntary actions>`; `actions` uses `f`, `c` (call or check), `r<to>` (raise to that
  many bb), `a` (all-in); `hands` is `AA=r100 AKs=r85,c15 ...`, 5% steps, folds implied, 0% omitted.
- `preflop_ev.bin`: float16 little-endian, 169 values per record in record order (hand classes in
  the order of `hand_classes` in `combos.json`); EV in bb from the start of the hand.
- `postflop/<pottype>_<hero>_vs_<villain>.bin.gz`: gzip (level 9) of `"NLHPOST1"`, uint32 header
  length, JSON header, body. Per flop: uint8 reach[OOP][1326], reach[IP][1326], then for each of the
  four root nodes (`oop_root`, `ip_vs_check`, `ip_vs_bet`, `oop_vs_checkbet`) uint8[1326][nact]
  indices into `freq_table` (0, 5, ..., 100).
- `test_vectors.json`: 300 preflop and 300 postflop entries with the expected decoded values.

**Commands** (from `nlh9max_str_200bb/`, engine in `../nlh_straddle`):

```
make -C ../nlh_straddle && make -C ../nlh_straddle test
python3 ../nlh_straddle/src/preflop_tree.py work2/config2.json work2/tree.json   # stage 1
setsid nohup sh ../nlh_straddle/src/chain_str.sh 4 > work2/chain.out 2>&1 &     # loop, variants, delivery (resumable)
#   = python3 src/pipeline3.py p3 ... (main loop), then P3_TAG=rake0|cap3|pct5 variants, then
#     sh src/deliver_str.sh 4 (final postflop pass, pack, validate, validate2, rake_report)
```
