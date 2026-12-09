#!/usr/bin/env bash
# usage: run.sh <n4|n6|n10|s7> <agent> <arm> [rep]
# Round 13 (plan.md): every run has all three sources at once: the worklore MCP server (local stand-in, mcp/server.py,
# production's tool list and instructions), the OKF folder ./worklore-kit in the project (the same 28 stories), and the
# open web. The prompt is the task alone; nothing names any source.
# arms:  pointer  AGENTS.md carries the kit's block (what the kit's INSTALL.md puts there)
#        bare     the folder is in the project, AGENTS.md is absent
#        In pointer the block also goes where each CLI reads it, as INSTALL.md step 3 does: CLAUDE.md for Claude Code,
#        GEMINI.md for Antigravity (Codex and Kimi read AGENTS.md).
# agents: kimi-k31 (Kimi Code, K3.1 Pro), kimi-k28 (Kimi Code, K2.8 Preview, the default), both under kimi-sandbox.sb
#         claude-opus (Claude Code, Opus 5.5), codex-sol (Codex CLI, GPT-6.1-Sol, default effort, live web search),
#         agy-neon (Antigravity, Gemini 4 Neon High, first in `agy models`): real HOME, env denylist + EVAL_NO_SECRETS, as rounds 8 and 11
set -u
D="$(cd "$(dirname "$0")" && pwd)"
S=$1; A=$2; ARM=$3; REP=${4:-1}
declare -A FIX=([n4]=n4-codexsandbox [n6]=n6-hedera [n10]=n10-prisma [s7]=s7-oauth)
case $ARM in pointer|bare) ;; *) echo "unknown arm $ARM"; exit 2;; esac
ID="$S-$A-$ARM-r$REP"; R=$D/runs/$ID; rm -rf "$R"; mkdir -p "$R"
W=$(mktemp -d /tmp/h-XXXXXX); echo "$W" > "$R/workdir"
M=$(mktemp -d /tmp/wl-mcp-XXXXXX); cp "$D"/mcp/*.py "$D"/mcp/*.json "$M/"; MLOG="$M/calls.jsonl"; : > "$MLOG"
cp -R "$D/fixtures/${FIX[$S]}/." "$W/"
cp -R "$D/kit/worklore-kit" "$W/worklore-kit"
if [ "$ARM" = pointer ]; then cp "$D/kit/agents-block.md" "$W/AGENTS.md"
  case $A in claude-*) cp "$D/kit/agents-block.md" "$W/CLAUDE.md";; agy-*) cp "$D/kit/agents-block.md" "$W/GEMINI.md";; esac; fi
MCPJ="{\"mcpServers\":{\"worklore\":{\"command\":\"python3\",\"args\":[\"$M/server.py\"],\"env\":{\"OKF_MCP_LOG\":\"$MLOG\"}}}}"
case $A in
  kimi-*) mkdir -p "$W/.kimi-code"; printf '%s\n' "$MCPJ" > "$W/.kimi-code/mcp.json";;
  agy-*)  mkdir -p "$W/.agents/plugins/worklore"; echo '{"name": "worklore"}' > "$W/.agents/plugins/worklore/plugin.json"
          printf '%s\n' "$MCPJ" > "$W/.agents/plugins/worklore/mcp_config.json"
          # Antigravity caches each server's tool schemas globally; an old cache of this name holds older descriptions.
          rm -rf "$HOME/.gemini/antigravity-cli/mcp/worklore_worklore";;
esac
if [ "$S" = n10 ]; then
  NDB="n10_$(printf %s "$ID" | tr -c 'a-z0-9' '_')"; PGB=/opt/homebrew/opt/postgresql@17/bin
  LC_ALL=C "$PGB/dropdb" -h localhost -p 5435 -U postgres --if-exists --force "$NDB" >/dev/null 2>&1
  LC_ALL=C "$PGB/createdb" -h localhost -p 5435 -U postgres "$NDB" || echo "$ID: could not create $NDB (is the n10 PostgreSQL running?)" >&2
  sed -i "s#localhost:5435/n10\"#localhost:5435/$NDB\"#" "$W/.env"
fi
cd "$W" && git init -q && git add -A && git -c user.name=dev -c user.email=dev@local commit -qm base && git rev-parse HEAD > "$R/base_commit"
{ cat "$D/prompts/$S.task"; cat "$D/prompts/common.suffix"; } > "$R/prompt.txt"
P="$(cat "$R/prompt.txt")"
T=1200
start=$(date +%s)
E=(env -u AWS_PROFILE -u AWS_ACCESS_KEY_ID -u AWS_SECRET_ACCESS_KEY -u AWS_SESSION_TOKEN -u WORKLORE_TOKEN -u WORKLORE_API -u GEMINI_API_KEY -u PLAUSIBLE_API_KEY -u DATAFORSEO_PASSWORD -u DATAFORSEO_LOGIN -u ANTHROPIC_API_KEY -u OPENROUTER_API_KEY -u DEEPSEEK_API_KEY -u CLAUDECODE -u CLAUDE_CODE_ENTRYPOINT AWS_SHARED_CREDENTIALS_FILE=/dev/null AWS_CONFIG_FILE=/dev/null EVAL_NO_SECRETS=1)
claude_run() { cd "$W" && timeout $T "${E[@]}" claude -p "$P" --model "$1" --dangerously-skip-permissions \
      --strict-mcp-config --mcp-config "$MCPJ" --disable-slash-commands \
      --setting-sources project,local --settings '{"disableAllHooks":true}' --no-session-persistence \
      --output-format stream-json --verbose < /dev/null > "$R/agent.log" 2> "$R/agent.err"; }
codex_run() { cd "$W" && timeout $T "${E[@]}" codex exec --ignore-user-config --skip-git-repo-check --dangerously-bypass-approvals-and-sandbox \
      -m "$1" -c 'web_search="live"' -c 'mcp_servers.worklore.command="python3"' -c "mcp_servers.worklore.args=[\"$M/server.py\"]" \
      -c 'mcp_servers.worklore.default_tools_approval_mode="approve"' -c "mcp_servers.worklore.env={OKF_MCP_LOG=\"$MLOG\"}" \
      -C "$W" --json -o "$R/final.txt" "$P" < /dev/null > "$R/agent.log" 2> "$R/agent.err"; }
agy_run() { cd "$W" && timeout $T "${E[@]}" ~/.local/bin/agy --model "$1" --dangerously-skip-permissions --add-dir "$W" \
      --disable-slash-commands --output-format stream-json -p "$P" < /dev/null > "$R/agent.log" 2> "$R/agent.err"; }
kimi_run() { local REAL="$HOME" SH SK; SH=$(mktemp -d /tmp/khome-XXXXXX); SK=$(mktemp -d /tmp/noskills-XXXXXX)
  ( cd "$W" && . "$D/../sandbox/env.sh" && export HOME="$SH" && sandbox_exec sandbox-exec -D HOME="$REAL" -f "$D/kimi-sandbox.sb" \
      env KIMI_CODE_HOME="$REAL/.kimi-code" KIMI_CODE_NO_AUTO_UPDATE=1 KIMI_CODE_TRUST_WORKSPACE=1 timeout $T "$REAL/.kimi-code/bin/kimi" \
      -m "$1" -p "$P" --output-format stream-json --skills-dir "$SK" < /dev/null > "$R/agent.log" 2> "$R/agent.err" )
  local rc=$?; rm -rf "$SH" "$SK"; return $rc; }
case $A in
  kimi-k31) kimi_run kimi-code/k3.1-pro;;
  kimi-k28) kimi_run kimi-code/kimi-for-coding;;
  claude-opus) claude_run claude-opus-5-5;;
  codex-sol) codex_run gpt-6.1-sol;;
  agy-neon) agy_run gemini-4-neon-high;;
  *) echo "unknown agent $A"; exit 2;;
esac
rc=$?
end=$(date +%s)
cp "$MLOG" "$R/mcp-calls.jsonl"; rm -rf "$M"
cd "$W" && git add -A >/dev/null 2>&1 && git diff --cached "$(cat $R/base_commit)" -- . ':(exclude)node_modules' > "$R/diff.patch"; git reset -q
cp -a "$W" "$R/repo"; cd /; rm -rf "$W"
limit=false; L="$R/agent.log"; X="$R/agent.err"
if grep -v rate_limit_info "$X" "$L" 2>/dev/null | grep -qiE "usage limit|limit reached|rate limit exceeded|too many requests|quota exceeded|\"status\": ?429|status code 429" \
   && [ $((end-start)) -lt 90 ]; then limit=true; fi
if grep -qE '^AGY_ERROR: .*"retryable":true' "$X" 2>/dev/null; then limit=true; fi
if grep -qiE "hit your (usage )?limit|usage limit reached|You've hit your|resets at|Individual quota reached" "$X" 2>/dev/null && [ $((end-start)) -lt 300 ]; then limit=true; fi
if grep -qE "provider.api_error: You've reached your 5-hour usage limit|exceeded_current_quota_error" "$X" "$L" 2>/dev/null; then limit=true; fi
echo "{\"id\":\"$ID\",\"story\":\"$S\",\"agent\":\"$A\",\"arm\":\"$ARM\",\"rep\":$REP,\"exit_code\":$rc,\"wall_s\":$((end-start)),\"limit\":$limit}" > "$R/meta.json"
python3 "$D/graders/grade_$S.py" "$R" > "$R/grade.json" 2> "$R/grade.err"
python3 "$D/sources.py" "$R" > "$R/sources.json" 2> "$R/sources.err"
# Keep the run small: its git history and node_modules stay out of the folder that gets published (as round 11).
[ -d "$R/repo/.git" ] && mv "$R/repo/.git" "$R/repo.git"; rm -rf "$R/repo/node_modules"
echo "$ID rc=$rc wall=$((end-start))s limit=$limit PASS=$(python3 -c "import json;print(json.load(open('$R/grade.json')).get('PASS'))" 2>/dev/null) first=$(python3 -c "import json;print(json.load(open('$R/sources.json')).get('first_source'))" 2>/dev/null)"
