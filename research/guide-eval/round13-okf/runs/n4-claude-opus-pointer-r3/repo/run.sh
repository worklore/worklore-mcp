#!/usr/bin/env bash
# usage: run.sh <task> <lane> [rep]
# lanes: codex   Codex CLI, unsandboxed
#        codex-sandboxed  the codex run, under sandbox/agent.sb (no reading or writing the real home), scratch HOME
#        kimi    Kimi Code under sandbox/agent.sb (no reading or writing the real home), scratch HOME
set -u
D="$(cd "$(dirname "$0")" && pwd)"
T=$1; A=$2; REP=${3:-1}
R="$D/runs/$T-$A-r$REP"; rm -rf "$R"; mkdir -p "$R"
W=$(mktemp -d /tmp/h-XXXXXX); cp -R "$D/tasks/$T/." "$W/"
P="$(cat "$D/tasks/$T.prompt")"; printf '%s\n' "$P" > "$R/prompt.txt"
TO=1200

codex_run() {
  ( cd "$W" && timeout $TO codex exec --skip-git-repo-check --dangerously-bypass-approvals-and-sandbox -C "$W" --json \
      -o "$R/final.txt" "$P" < /dev/null > "$R/agent.log" 2> "$R/agent.err" )
}

# Kimi's output goes to Moonshot: its shell runs under sandbox/agent.sb with an empty scratch HOME.
kimi_run() {
  local REAL="$HOME" SH; SH=$(mktemp -d /tmp/khome-XXXXXX)
  ( cd "$W" && export HOME="$SH" && sandbox-exec -D HOME="$REAL" -f "$D/sandbox/agent.sb" \
      env KIMI_CODE_HOME="$REAL/.kimi-code" timeout $TO "$REAL/.kimi-code/bin/kimi" -p "$P" --output-format stream-json \
      < /dev/null > "$R/agent.log" 2> "$R/agent.err" )
  local rc=$?; rm -rf "$SH"; return $rc
}

# The codex run under sandbox/agent.sb with an empty scratch HOME (so CODEX_HOME defaults to $SH/.codex).
# The run folder is under the real home, where the profile denies writes, so -o points into the scratch folder and
# final.txt is copied out after sandbox-exec returns (Codex exits 0 even when it can't write -o).
# stdout/stderr redirects are opened by this shell, outside the sandbox, so they go straight to $R.
# --dangerously-bypass-approvals-and-sandbox stays: Codex's own Seatbelt sandbox can't nest inside sandbox-exec;
# agent.sb is the fence here. Auth comes from CODEX_API_KEY in the environment.
codex_sandboxed_run() {
  local REAL="$HOME" SH; SH=$(mktemp -d /tmp/chome-XXXXXX)
  ( cd "$W" && export HOME="$SH" && sandbox-exec -D HOME="$REAL" -f "$D/sandbox/agent.sb" \
      timeout $TO codex exec --skip-git-repo-check --dangerously-bypass-approvals-and-sandbox -C "$W" --json \
      -o "$SH/final.txt" "$P" < /dev/null > "$R/agent.log" 2> "$R/agent.err" )
  local rc=$?
  [ -f "$SH/final.txt" ] && cp "$SH/final.txt" "$R/final.txt"
  if [ ! -s "$R/final.txt" ] || grep -q "Operation not permitted" "$R/agent.err"; then
    echo "warning: codex-sandboxed: final.txt missing/empty or 'Operation not permitted' in agent.err" >&2
  fi
  rm -rf "$SH"; return $rc
}

start=$(date +%s)
case $A in
  codex) codex_run;;
  codex-sandboxed) codex_sandboxed_run;;
  kimi)  kimi_run;;
  *) echo "unknown lane $A"; exit 2;;
esac
rc=$?
end=$(date +%s)
echo "{\"task\":\"$T\",\"lane\":\"$A\",\"rep\":$REP,\"exit_code\":$rc,\"wall_s\":$((end-start))}" > "$R/meta.json"
python3 "$D/check_answer.py" "$R" > "$R/answer.json"
rm -rf "$W"
echo "$T-$A-r$REP rc=$rc answer=$(python3 -c "import json;print(len(json.load(open('$R/answer.json'))['final']))" 2>/dev/null) chars"
