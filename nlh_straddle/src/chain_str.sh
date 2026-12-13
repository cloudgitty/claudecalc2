#!/bin/sh
# After the main converging loop (src/pipeline3.py, tag p3): the three rake variants through the same
# loop, started from the main loop's last round (rake-free control, cap 3bb, rake 5%), then delivery.
# Run from the build folder:   setsid nohup sh ../nlh_straddle/src/chain_str.sh [variant_rounds] &
# Resumable: each step skips what is finished (pipeline3 resumes its rounds; <tag>_last.txt marks done).
set -e
E=$(cd "$(dirname "$0")/.." && pwd)
VR=${1:-4}
export NLH_CONFIG=work2/config2.json NLH_TREE=work2/tree.json
while [ ! -f work2/p3_last.txt ]; do sleep 60; done
S=$(dirname "$(cut -d' ' -f1 work2/p3_last.txt)")
run() {  # tag pct cap
  [ -f work2/$1_last.txt ] && return 0
  # the user chose a looser preflop stopping rule for the rake variants (0.3; main run 0.2)
  PF_TOL=${VARIANT_PF_TOL:-0.3} P3_TAG=$1 RAKE_PCT=$2 RAKE_CAP=$3 python3 $E/src/pipeline3.py $S none $VR >> work2/$1.out 2>&1
}
run rake0 0 0
run cap3 0.10 3
run pct5 0.05 5
sh $E/src/deliver_str.sh 4 >> work2/deliver.out 2>&1
echo CHAIN_DONE >> work2/deliver.out
