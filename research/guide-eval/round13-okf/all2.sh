#!/usr/bin/env bash
# The three lanes added 2026-12-09 00:30 at Valentina's request, each on its own subscription, in parallel with
# all.sh (Kimi). Antigravity runs one at a time anyway (one lane).
D="$(cd "$(dirname "$0")" && pwd)"
date '+%F %T' > "$D/all2.started"
for A in claude-opus codex-sol agy-neon; do LIMIT_PASSES=${LIMIT_PASSES:-6} "$D/lane.sh" $A 5 & done
wait
date '+%F %T' > "$D/all2.finished"
