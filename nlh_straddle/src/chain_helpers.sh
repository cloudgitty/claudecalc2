#!/bin/sh
# Main-session chain when the rake variants run on helper sessions (src/handoff.py, src/variant_helper.sh);
# replaces chain_str.sh. From the build folder:
#   setsid nohup sh ../nlh_straddle/src/chain_helpers.sh [jobs] > work2/chain.out 2>&1 &
# 1. wait for the main loop (work2/p3_last.txt), export handoff/, commit and push it, mark
#    work2/handoff_ready (the helpers are started from there);
# 2. meanwhile the delivery's full 100-flop postflop pass on the main loop's final preflop;
# 3. wait for handback/<tag>/DONE of rake0, cap3, pct5 (git pull every 10 min), collect, deliver.
# Resumable: every step skips what is finished.
set -e
E=$(cd "$(dirname "$0")/.." && pwd)
J=${1:-4}
export NLH_CONFIG=work2/config2.json NLH_TREE=work2/tree.json
[ -f work2/river/corr.json ] && export RIVER_CORR=work2/river/corr.json
B=$(basename "$(pwd)")
push() {
  for i in 1 2 3 4 5 6; do
    git pull -q --no-rebase --no-edit origin part-b-solver || git merge --abort
    git push -q -u origin part-b-solver && return 0
    sleep $((2 ** i))
  done
  return 1
}
while [ ! -f work2/p3_last.txt ]; do sleep 60; done
[ -f work2/river/corr.json ] && export RIVER_CORR=work2/river/corr.json
if [ ! -f work2/handoff_ready ]; then
  python3 $E/src/handoff.py export
  git add -A handoff
  git commit -qm "$B: hand-off for the rake variants on helper sessions

Co-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01Xh1SLG9q2fz5cKSV5JmQFu" || true
  push
  date -u > work2/handoff_ready
  echo HANDOFF_READY
fi
P=$(cut -d' ' -f1 work2/p3_last.txt)
D=work2/deliver; mkdir -p $D
[ -f $D/ranges/spots.json ] || python3 $E/src/spots.py $P $D/ranges > $D/spots.txt
python3 $E/src/run_postflop.py $D/ranges $D/solves all all $J > $D/solves.log
echo DELIVER_SOLVES_DONE
until [ -f handback/rake0/DONE ] && [ -f handback/cap3/DONE ] && [ -f handback/pct5/DONE ]; do
  sleep 600
  git pull -q --no-rebase --no-edit origin part-b-solver || git merge --abort || true
done
python3 $E/src/handoff.py collect rake0 cap3 pct5
sh $E/src/deliver_str.sh $J >> work2/deliver.out 2>&1
echo CHAIN_DONE >> work2/deliver.out
echo CHAIN_DONE
