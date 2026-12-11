# 600bb straddle build: how to run it

The 600bb build of the 9-max straddle solve. `PROMPT.md` is the task. The engine is `../nlh_straddle`,
the same engine that produced `../nlh9max_str_200bb` (delivered) and `../nlh9max_str_400bb` (running in a
cloud session). Read `../nlh9max_str_200bb/REPORT.md` for the method and `../nlh9max_str_400bb/PROGRESS.md`
for the 400bb measurements.

## Rules from the user (keep them)

- No cuts: every reached spot on all 100 flops in every round, rake variants (rake0, cap3, pct5) 4 rounds
  each. Ask before any flop cut, spot drop, or a cost overrun above 50% of the estimate you report.
- Do not reuse results from other stack depths. Code, equity tables and the flop clustering may be reused.
- Do not change the output formats or the `combos.json` enumeration. Do not copy GPL solver code.
- Branch `part-b-solver`. Touch only `nlh9max_str_600bb/` (and engine fixes in `nlh_straddle/` if needed):
  the 400bb run commits to the same branch, so `git pull --no-rebase` before every push.
- Keep big files out of git (`work/`, `work2/` are ignored). Commit `PROGRESS.md` after each stage.
- Print seat labels from code, never type them by hand.

## Steps (run from `nlh9max_str_600bb/`)

```
# 0. build and test the engine (needs gcc with OpenMP and python3 with numpy)
make -C ../nlh_straddle && make -C ../nlh_straddle test
#    macOS: Apple clang has no -fopenmp; use Homebrew gcc (brew install gcc; make CC=gcc-14) and, on
#    Apple silicon, replace -march=native with -mcpu=native in ../nlh_straddle/Makefile if gcc rejects it.

# 1. folders, equity tables (exact, stack-independent), preflop tree
mkdir -p work/s3 work2
cp config2.json work2/config2.json
../nlh_straddle/build/equity work                      # writes work/eq169.bin, work/eq1326.bin
NLH_CONFIG=config.json python3 ../nlh_straddle/src/preflop_tree.py config.json work/tree.json   # + tree.txt
#    report: node count, decisions, flop terminals, all-in terminals, how often the 40% 4-bet rule fires

# 2. rake unit tests ran in step 0 (make test)

# 3. first preflop solve with fixed R (resumable: re-running continues from work/s3/pre.state)
NLH_CONFIG=config.json python3 ../nlh_straddle/src/rmodel.py fixed work work/rfile_fixed.bin
NLH_CONFIG=config.json ../nlh_straddle/build/preflop work 4000 work/s3/pre work/rfile_fixed.bin <threads>
#    measure seconds per 50 iterations first; worst exploitability should end well under 1 bb/100

# 4. postflop throughput: 2 flops per reached spot
export NLH_CONFIG=work2/config2.json NLH_TREE=work2/tree.json
ln -f work/tree.json work/tree.txt work/eq169.bin work/eq1326.bin work2/
python3 ../nlh_straddle/src/spots.py work/s3/pre work2/tput/ranges          # reached spots and SPRs
python3 ../nlh_straddle/src/run_postflop.py work2/tput/ranges work2/tput/solves 0,50 all <jobs>
#    each solve's .json has "seconds"; estimate per round = sum over spots of mean seconds x 100 flops,
#    plus preflop (~3 chunks of 1,000 iterations per round); about 20 rounds (8 main + 3 variants x 4).
#    Write the estimate in PROGRESS.md and ask the user before starting the loop.

# 5-8. converging loop, rake variants, delivery (resumable; re-run the same commands after a restart)
nohup python3 ../nlh_straddle/src/pipeline3.py work/s3 none 8 >> work2/p3.out 2>&1 &
nohup sh ../nlh_straddle/src/chain_str.sh 4 > work2/chain.out 2>&1 &
#    chain_str.sh waits for work2/p3_last.txt, runs rake0, cap3, pct5, then deliver_str.sh
#    (final postflop pass, pack, validate, validate2, rake_report).
```

Thread counts: `pipeline3.py` passes 4 preflop threads and 4 postflop jobs (lines with `preflop work2` and
`run_postflop.py ... 4`); on a machine with more cores, make these configurable (e.g. an environment
variable) rather than editing per run. Memory: a 400bb preflop state is 1.25 GB, a 400bb limped-pot
postflop solve ~550 MB; expect more at 600bb.

## What 400bb measured (for comparison, not for reuse)

Tree 926,138 nodes; ~2.2 h per 1,000 preflop iterations on 4 cores; postflop seconds per flop on one
thread: single-raised 18-396, 3-bet 16-39, 4-bet 1-6, limped straddle-vs-BB pot ~2,000 (SPR 88). Total
estimate ~550-600 h on 4 cores. 600bb will be larger.

## Delivery

When `deliver_str.sh` has finished: write `REPORT.md` (method, results, every approximation, the SPRs, how
often the 4-bet rule fired, which spots were solved only to the turn and where the river is a modelled
terminal, wall clock, CPU-hours, file sizes), zip the deliverables plus `src` as
`nlh9max_str_600bb.zip` at the repository root, commit and push.
