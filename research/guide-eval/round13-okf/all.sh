#!/usr/bin/env bash
# K3.1 Pro first (the question's main agent), then K2.8 with what the 5-hour limits leave. Sequential: both share
# one Kimi quota, and two parallel lanes would leave both half done by morning.
D="$(cd "$(dirname "$0")" && pwd)"
date '+%F %T' > "$D/all.started"
LIMIT_PASSES=${LIMIT_PASSES:-6} "$D/lane.sh" kimi-k31 5
LIMIT_PASSES=${LIMIT_PASSES:-6} "$D/lane.sh" kimi-k28 5
date '+%F %T' > "$D/all.finished"
