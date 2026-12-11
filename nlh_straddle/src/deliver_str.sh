#!/bin/sh
# Delivery for a straddle build after the converging loop (src/pipeline3.py) and its rake variants,
# run from the build folder:   sh ../nlh_straddle/src/deliver_str.sh [jobs]
# 1. full 100-flop postflop pass on the loop's final preflop (work2/p3_last.txt), every spot;
#    spots the equilibrium does not reach (or that are not heads-up) are packed "reached": false;
# 2. packing (preflop.json, preflop_ev.bin, postflop/);
# 3. section 5 validation (rake-free control: the rake0 variant's last round), the loop checks
#    (validate2.py) and rake_report.md (main run, rake 0, cap 3bb, rake 5%).
# Resumable: finished solves are skipped.
set -e
E=$(cd "$(dirname "$0")/.." && pwd)
J=${1:-4}
export NLH_CONFIG=work2/config2.json NLH_TREE=work2/tree.json
[ -f work2/river/corr.json ] && export RIVER_CORR=work2/river/corr.json
P=$(cut -d' ' -f1 work2/p3_last.txt)
last() { [ -f work2/$1_last.txt ] && cut -d' ' -f1 work2/$1_last.txt; }
R0=$(last rake0); C3=$(last cap3); P5=$(last pct5)
D=work2/deliver; mkdir -p $D
[ -f $D/ranges/spots.json ] || python3 $E/src/spots.py $P $D/ranges > $D/spots.txt
python3 $E/src/remote_postflop.py $D/ranges $D/solves all all $J > $D/solves.log
python3 $E/src/pack.py preflop $P . > $D/pack.log
python3 $E/src/pack.py postflop $D/ranges $D/solves . >> $D/pack.log
python3 $E/src/validate.py . $P $D/ranges $D/solves $R0 > $D/validate.log 2>&1 || true
python3 $E/src/validate2.py validation.md > $D/validate2.log 2>&1 || true
MAIN_SOLVES=$D/solves python3 $E/src/rake_report.py rake_report.md $P $R0 "cap 3bb=$C3" "rake 5%=$P5" > $D/rake_report.log 2>&1 || true
echo DELIVER_DONE >> $D/solves.log
