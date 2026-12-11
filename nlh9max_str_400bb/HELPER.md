# Rake-variant helper sessions (400bb)

The user asked for the three rake checks of the 400bb build to run in parallel on three helper
sessions instead of one after another in the main session. Each helper runs one variant:

| tag   | rake            | command arguments |
|-------|-----------------|-------------------|
| rake0 | none (control)  | `rake0 0 0`       |
| cap3  | 10%, cap 3bb    | `cap3 0.10 3`     |
| pct5  | 5%, cap 5bb     | `pct5 0.05 5`     |

How it works: `nlh_straddle/src/handoff.py`.
- The main session exports the inputs to `handoff/` when its converging loop ends. The inputs are the
  main loop's final strategy (float16), its R fits, the river correction, the config and the equity tables.
- Each helper rebuilds the tree, checks it against the main tree's md5, runs its variant through
  `pipeline3.py` (4 rounds), and pushes `handback/<tag>/`.
- `nlh_straddle/src/chain_helpers.sh` in the main session collects the hand-backs and runs the delivery.

## Steps for a helper session

From the repository root on branch `part-b-solver`, after `git pull --no-rebase`:

```
cd nlh9max_str_400bb
ls handoff/manifest.json          # must exist (the main loop has finished)
export CLAUDE_SESSION_URL=<this session's URL, for the commit trailers>
setsid nohup sh ../nlh_straddle/src/variant_helper.sh <tag> <pct> <cap> > <tag>_helper.out 2>&1 < /dev/null &
```

The script ends with `HELPER_DONE <tag>` in `work2/<tag>.out`, once `handback/<tag>/` is pushed.

## Rules

- Keep a background watcher running at all times: the container is reclaimed when the session is idle.
  - Use an until-loop of at most 6,500 s that waits for `HELPER_DONE` or for the process to disappear.
  - Re-arm it each time it ends.
- After a container restart, re-run the same `variant_helper.sh` command. Everything resumes.
- Touch only `nlh9max_str_400bb/handback/<tag>/`, `nlh9max_str_400bb/checkpoints/<tag>_r*/` and
  `nlh9max_str_400bb/PROGRESS3_<tag>.md`. The scripts commit exactly these.
- Run `git pull --no-rebase` before every push, because other sessions push to the same branch.
- Never force-push. Do not open pull requests.
- The first round starts the preflop solve cold, because the solver state is not handed over. It runs
  more 1,000-iteration chunks than later rounds: expect about 10-20 h for that preflop step, then about
  27 h per round in all.
- When done, send the parent session one short message with the variant's final RFI widths and its
  largest RFI move per round. These are the last lines of `work2/<tag>.out`.
