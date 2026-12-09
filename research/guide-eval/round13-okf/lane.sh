#!/usr/bin/env bash
# usage: lane.sh <agent> [reps]  as round 11: reps in the OUTER loop; a run marked "limit" is deleted and redone on a
# later pass; passes repeat 30 minutes apart until every cell has a result or LIMIT_PASSES is reached.
D="$(cd "$(dirname "$0")" && pwd)"
A=$1; REPS=${2:-5}
ALL=(n6 s7 n4 n10)
ARMS=(pointer bare)
LIMIT_PASSES=${LIMIT_PASSES:-10}
bad() { [ -f "$1/meta.json" ] && grep -qE '"limit":true' "$1/meta.json"; }
one() { local R="$D/runs/$1-$A-$2-r$3"
  if [ -f "$R/grade.json" ]; then bad "$R" || return; echo "REDO $1 $2 r$3" >> "$D/lane-$A.out"; rm -rf "$R"; fi
  EVAL_NO_SECRETS=1 "$D/run.sh" "$1" "$A" "$2" "$3" >> "$D/lane-$A.out" 2>&1
  if bad "$R"; then echo "LIMIT $1 $2 r$3 (will redo)" >> "$D/lane-$A.out"; rm -rf "$R"; fi; }
missing() { local n=0; for REP in $(seq 1 "$REPS"); do for S in "${ALL[@]}"; do for ARM in "${ARMS[@]}"; do
  [ -f "$D/runs/$S-$A-$ARM-r$REP/grade.json" ] || n=$((n+1)); done; done; done; echo $n; }
pass=0
while :; do
  for REP in $(seq 1 "$REPS"); do for S in "${ALL[@]}"; do for ARM in "${ARMS[@]}"; do one "$S" "$ARM" "$REP"; done; done; done
  pass=$((pass+1)); m=$(missing)
  [ "$m" = 0 ] && break
  [ "$pass" -ge "$LIMIT_PASSES" ] && { echo "LANE_GAVE_UP after $pass passes, $m cells missing" >> "$D/lane-$A.out"; break; }
  echo "$(date '+%F %T') pass $pass done, $m cells missing; sleeping 30 min" >> "$D/lane-$A.out"; sleep 1800
done
echo "$(date '+%F %T') LANE_DONE" >> "$D/lane-$A.out"
