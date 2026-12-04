#!/bin/sh
# Delivery after the converging loop (src/pipeline3.py), run from the build folder:
#   sh ../nlh_improve/src/phaseD3.sh [jobs]
# 1. a full 100-flop postflop pass on the loop's last preflop (work2/p3_last.txt);
# 2. the spots that preflop never reaches: src/fill_orig.py keeps the improved delivery's fills
#    (solved on the original build's exact ranges) and rebuilds the original ranges from the original
#    build's preflop.json (git, before the improved delivery) for any other; those are solved here.
#    (checkpoints/start is NOT the original build: it is an early solve on the improved tree.)
# 3. packing (preflop.json, preflop_ev.bin, postflop/), the section 5 validation and validate2.
# rake_report.md is not re-run: the rake variants (rake 0, cap 3bb, rake 5%) are the earlier run's
# (REPORT.md section 0 says so); validate.py takes the rake-0 control from checkpoints/rake0_r10.
# Resumable: finished solves are skipped.
set -e
E=$(cd "$(dirname "$0")/.." && pwd)
J=${1:-4}
export NLH_CONFIG=work2/config2.json NLH_TREE=work2/tree.json
P=$(cut -d' ' -f1 work2/p3_last.txt)
D=work2/deliver; F=work2/fill2; mkdir -p $D $F
# original build's preflop.json (for the fill)
[ -f work2/orig_preflop.json ] || git show c16858d^:nlh9max_200bb/preflop.json > work2/orig_preflop.json
# rake-0 control summary for validate.py
[ -f work2/rake0_r10/summary.json ] || python3 $E/src/restore_ckpt.py rake0_r10
# 1. postflop pass on the delivered preflop
[ -f $D/ranges/spots.json ] || python3 $E/src/spots.py $P $D/ranges > $D/spots.txt
python3 $E/src/run_postflop.py $D/ranges $D/solves all all $J > $D/solves.log
# 2. fill
python3 $E/src/fill_orig.py work2/orig_preflop.json $F/ranges > $F/fill.txt
S=$(sed -n 's/^solve: //p' $F/fill.txt)
[ -n "$S" ] && python3 $E/src/run_postflop.py $F/ranges $D/solves all "$S" $J > $F/solves.log
# 3. pack and validate
python3 $E/src/pack.py preflop $P . > $D/pack.log
python3 $E/src/pack.py postflop $F/ranges $D/solves . >> $D/pack.log
python3 $E/src/validate.py . $P $F/ranges $D/solves work2/rake0_r10/pre > $D/validate.log 2>&1 || true
python3 $E/src/validate2.py validation.md > $D/validate2.log 2>&1 || true
echo PHASED3_DONE >> $D/solves.log
