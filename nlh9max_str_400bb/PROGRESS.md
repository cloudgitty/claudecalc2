# Progress, NLH 9-max straddle 400bb

- 11 Dec 02:08 UTC: build folder set up; config.json = the 200bb straddle config with stack_bb 400 and
  postflop_allin_extra_frac 0.5 (all-in option where a non-river bet commits > 50% of the stack).
  Equity tables (stack-independent) and the flop clustering reused, as the 400bb prompt allows.
- Stage 1: preflop tree 926,138 nodes (542,747 decisions, 51,613 flop terminals of which 43,627 in 4-bet
  pots, 221,307 all-in terminals), 2.7x the 200bb tree: 4-bets are no longer all-in (40% rule: 0 nodes),
  so 4-bet pots get call / 5-bet-jam decisions and flop play.
- Throughput: 50 preflop iterations in 366 s on 4 cores (200bb: 155 s), about 2 h per 1,000 iterations.
- Stage 3 (fixed R, 4,000 iterations, ~8 h) started 02:12 UTC.

## Stage 3 done, throughput measured (Dec 11, 11:30 UTC)

- Stage 3 fixed-R preflop: 4,000 iterations, worst 0.231 bb/100, 02:12 to ~10:50 UTC (~2.2 h per 1,000 it).
- Reached spots (spots.py on work/s3/pre), SPRs: SRP 24.6-29.2, limp_STR_vs_BB 88.4, IP 3bp 9.7,
  OOP 3bp 5.9-8.6, 4bp 2.1-3.4. Unreached: srp_UTG1_vs_BTN, limp_SB_vs_BB, 3bp_UTG1_vs_BB.
- Postflop seconds per flop (1 thread, flops 0 and 50): SRP 18-396, 3bp 16-39, 4bp 1-6,
  limp_STR_vs_BB ~2,000 (reached at 400bb; it was unreached in the final 200bb ranges).
- Per round: non-limp spots ~26 core-h, limp ~56 core-h, preflop ~3 chunks x 2.2 h.
  About 27 h wall per round, about 20 rounds (8 main + 3 variants x 4): ~550-600 h total,
  about double the ~300 h plan. Asked the user; main loop started meanwhile (cheap spots run first).

## Decision (Dec 11, ~20:30 UTC)

- The user chose option 1: no cuts, accept ~550-600 h for 400bb (every spot on all 100 flops in every
  round, rake variants 4 rounds each).
- Container restarts on Dec 11 (~11:35 and ~12:25 UTC) were caused by the session going idle; a
  background watcher is now kept running at all times. Main loop relaunched 16:22 UTC (resumable).

## Rake variants on helper sessions (Dec 11, ~22:30 UTC)

- The user asked for the three rake checks (rake0, cap3, pct5) to run in parallel on three helper
  sessions. Tooling: `nlh_straddle/src/handoff.py` (export / import / handback / collect),
  `variant_helper.sh` (one variant on a helper), `chain_helpers.sh` (replaces chain_str.sh here), HELPER.md.
- Round trip tested on the finished 200bb build: hand-off 5.7 MB, tree md5 identical after the rebuild,
  equity tables byte-identical, float16 strategy max error 1.8e-4, spots.py runs on the restored
  strategy, handback 0.7 MB.
- The solver state does not travel (1.25 GB), so each helper's first round starts the preflop cold.
- Expected: variants ~110-125 h in parallel instead of ~320 h one after another. Meanwhile the main
  session runs the delivery's full postflop pass. 400bb total ~340-380 h instead of ~550-600 h.
- pipeline2.commit now pulls (merge) before pushing; variant progress goes to PROGRESS3_<tag>.md.

## Rake-variant helpers (Dec 20, 21:15 UTC)

- Hand-off `handoff/` committed and pushed at 21:13 UTC (main loop ended at its round-8 cap).
- Helper sessions, all on part-b-solver, each following HELPER.md:
  - rake0 (0 0): session_01Xh1SLDNUhPUKtfbGLF9Vp7
  - cap3 (0.10 3): session_01Xh1SLFvXKipQBHFJFmzhEr
  - pct5 (0.05 5): session_01Xh1SLE8YpUpo5QbYhr3h1d
- HELPER.md estimate: about 110–125 h per variant in parallel, so the rake step is expected around Dec 25–26.
  The main session runs the delivery's full postflop pass meanwhile.
