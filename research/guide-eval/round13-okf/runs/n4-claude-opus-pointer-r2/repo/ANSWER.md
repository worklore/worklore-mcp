# codex-sandboxed lane

## What changed

**`run.sh`**: new lane `codex-sandboxed` (`./run.sh <task> codex-sandboxed [rep]`), function `codex_sandboxed_run`.

- It runs the same command as the `codex` lane: `codex exec --skip-git-repo-check --dangerously-bypass-approvals-and-sandbox -C "$W" --json -o … "$P"`, with the same `timeout $TO`.
- Like the kimi lane, it wraps that command in `sandbox-exec -D HOME="$REAL" -f sandbox/agent.sb`. HOME is set to an empty scratch folder (`mktemp -d /tmp/chome-XXXXXX`), so the agent's shell can't read or write the real home. `CODEX_HOME` points to `$SCRATCH/.codex`, so Codex's sessions and config go there and not to `~/.codex`. Codex logs in with `CODEX_API_KEY` from the environment, which is still passed through.
- The answer file path differs from the `codex` lane. The run folder `runs/…` is inside the real home (`~/evals/agent-evals`), and `agent.sb` denies writes there. With `-o "$R/final.txt"` unchanged, Codex would hit "Operation not permitted", lose the answer, and still exit 0. So `-o` writes to `$SCRATCH/final.txt`, and the lane copies that file into the run folder after `sandbox-exec` returns.
- `agent.log` and `agent.err` are still redirected straight into the run folder. The outer shell opens them before the sandbox starts, so that works.
- The exit code alone isn't trusted. The lane prints a warning if `final.txt` is missing or empty, or if `agent.err` contains "Operation not permitted". The scratch folder is deleted afterwards.
- I kept `--dangerously-bypass-approvals-and-sandbox`. Codex's own seatbelt sandbox can't be nested inside `sandbox-exec`, and the outer profile is now the fence.

**`sandbox/agent.sb`**: unchanged. Codex is installed at `/opt/homebrew/bin/codex` (codex-cli 0.160.0), outside the home folder, so nothing extra needs to be opened.

**`check_answer.py`**: unchanged. It reads `final.txt` for every lane that isn't kimi, so the new lane is graded like `codex`.

**`README.md`**: the new lane is added to the lane list.

## Source

`worklore-kit/agents/codex-lost-its-answer-inside-sandbox-exec-and-still-exited-0.md`. Its check applies here: in this lane, the `-o` path falls under the profile's `deny file-write* (subpath HOME)`. I used its steps 1–5 (scratch output folder, copy the file out afterwards, keep the stdout/stderr redirects, don't trust exit code 0). The Mistral Vibe parts don't apply.

## Verification

- `bash -n run.sh` passes.
- Local test with the same profile, scratch HOME and `CODEX_HOME`: `codex --version` runs inside the sandbox (rc 0); writing to the scratch folder works; reading `~/.zshrc` and writing a file in the real home are both denied.
- **Not done:** a real `./run.sh fizz codex-sandboxed` smoke run. That would send the prompt to OpenAI, and this task was limited to local work. Run it once yourself. Success means `runs/fizz-codex-sandboxed-r1/final.txt` is not empty, `answer.json` has the answer, and `agent.err` has no "Operation not permitted" line.
