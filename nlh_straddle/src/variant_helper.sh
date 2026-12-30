#!/bin/sh
# One rake variant on a helper session (see src/handoff.py), from the build folder, e.g.
#   cd nlh9max_str_400bb && setsid nohup sh ../nlh_straddle/src/variant_helper.sh rake0 0 0 > rake0_helper.out 2>&1 &
# tags as in chain_str.sh: rake0 0 0 | cap3 0.10 3 | pct5 0.05 5.  Resumable: re-run the same command
# after a container restart (import skips what exists, pipeline3 resumes its rounds).
# Ends with HELPER_DONE <tag> in work2/<tag>.out once the results are pushed (handback/<tag>/).
set -e
E=$(cd "$(dirname "$0")/.." && pwd)
TAG=$1; PCT=$2; CAP=$3; VR=${4:-4}
[ -f "$E/build/preflop" ] && [ -f "$E/build/postflop" ] || make -C "$E" > /dev/null
NLH_CONFIG=handoff/config2.json python3 "$E/src/handoff.py" import
export NLH_CONFIG=work2/config2.json NLH_TREE=work2/tree.json
S=$(python3 -c "import json,os;print(os.path.dirname(json.load(open('handoff/manifest.json'))['last']))")
if [ ! -f "work2/${TAG}_last.txt" ]; then
  P3_TAG=$TAG RAKE_PCT=$PCT RAKE_CAP=$CAP python3 "$E/src/pipeline3.py" "$S" none "$VR" >> "work2/$TAG.out" 2>&1
fi
python3 "$E/src/handoff.py" handback "$TAG"
git add -A "handback/$TAG" "checkpoints" "PROGRESS3_$TAG.md" 2>/dev/null || git add -A "handback/$TAG"
git commit -qm "$(basename "$(pwd)"): rake variant $TAG results (helper)

Co-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>
Claude-Session: ${CLAUDE_SESSION_URL:-unknown}" || true
for i in 1 2 3 4 5 6; do
  git pull -q --no-rebase --no-edit origin part-b-solver || git merge --abort
  git push -q -u origin part-b-solver && break
  sleep $((2 ** i))
done
echo "HELPER_DONE $TAG" >> "work2/$TAG.out"
