#!/bin/bash
# Final frozen scoring on all five sets, flag off (old caches), flag off (new caches), flag on (new caches).
# Run from the main checkout: bash <worktree>/scripts/indochine100k/whole_guard_final.sh
S=/Users/airm1/Work/Projects/vma-indochine/scripts/indochine100k
PY=$PWD/work/ocr/.venv-train/bin/python
D=work/indochine-100k; G=$D/whole-guard
export NN_WEIGHTS=$D/tick-nn3/weights.pt READER=nnlex3 NN_NOWHOLE=1 NN_TAU=3 NN_G=-1 NN_WIN=1.0 PYTHONPATH=$S
run() { # name labels cropsdir oldcache
  name=$1; lab=$2; dir=$3; old=$4
  echo "== $name flag OFF, old cache"; LABELS=$lab DUMP=$G/out-$name-off-old.json $PY $S/false_accept.py $dir $old
  echo "== $name flag ON (reads with guard features: $G/reads-$name-v3g.json)"
  LABELS=$lab NN_WHOLE_GUARD=1 DUMP=$G/out-$name-on.json $PY $S/false_accept.py $dir $G/reads-$name-v3g.json
  echo "== $name flag OFF, new cache"; LABELS=$lab DUMP=$G/out-$name-off-new.json $PY $S/false_accept.py $dir $G/reads-$name-v3g.json
}
run g1 tick-labels-blind300-adjudicated.json $D/tick-harvest-all $D/tick-blind/reads-v3.json
run g2 tick-labels-blind300-2-checked.json $D/tick-harvest-all $D/tick-blind-2/reads-v3.json
run g3 tick-labels-blind300-3-checked.json $D/tick-harvest-all $D/tick-blind-3/reads-v3.json
run s325 tick-labels-325-stage1-checked.json $D/tick-325-blind $D/tick-325-blind/reads-v3.json
run lonv2 tick-labels-325-lon-v2-claude.json $D/tick-325-lon-v2 $D/tick-325-lon-v2/reads-v3.json
