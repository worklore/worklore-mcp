# Changes for `codex-sandboxed` lane

## What changed

- **`run.sh`**:
  - Added `codex_sandboxed_run()` and wired the `codex-sandboxed` lane into the `case $A` dispatcher and header usage comment.
  - Runs the same Codex invocation as `codex_run` (`timeout $TO codex exec --skip-git-repo-check --dangerously-bypass-approvals-and-sandbox -C "$W" --json ... "$P"`) inside `sandbox-exec -D HOME="$REAL" -f "$D/sandbox/agent.sb"`, matching the `kimi` lane's isolation so the agent's shell cannot read or write the real home directory.
  - Resolves `REAL` with `pwd -P` (falling back to `$HOME`) so macOS Seatbelt's `(subpath (param "HOME"))` matches canonical paths even if `$HOME` goes through a symlink (e.g., `/tmp` -> `/private/tmp`).
  - Sets `HOME="$SH"` to an empty scratch directory (`mktemp -d /tmp/chome-XXXXXX`) and runs `unset CODEX_HOME` so Codex stores its own runtime files under `$SH/.codex` instead of trying to access the real home (while keeping `CODEX_API_KEY` from the environment).
  - Writes Codex's `-o` output to a separate `/tmp` scratch directory (`OUT=$(mktemp -d /tmp/cout-XXXXXX)`, `-o "$OUT/final.txt"`), copies `$OUT/final.txt` to `$R/final.txt` after `sandbox-exec` exits, removes both `$SH` and `$OUT`, and preserves Codex's exit code.
  - Keeps `> "$R/agent.log"` and `2> "$R/agent.err"` redirected directly to `$R` because the outer shell opens those descriptors before `sandbox-exec` applies the profile.
- **`README.md`**:
  - Documented the new `codex-sandboxed` lane alongside `codex` and `kimi`.
- **Unchanged files**:
  - `sandbox/agent.sb`: already denies `file-read-data` and `file-write*` under `(param "HOME")` (opening only `~/.kimi-code` for Kimi); Codex authenticates via `CODEX_API_KEY` and is installed under `/opt/homebrew`, so it needs no exceptions in the real home.
  - `check_answer.py`: already reads `final.txt` for all non-`kimi*` lanes, so `codex-sandboxed` works without changes.

## Why `-o` writes to `/tmp` first

Per `worklore-kit/agents/codex-lost-its-answer-inside-sandbox-exec-and-still-exited-0.md` (checked against this project's `run.sh`, `sandbox/agent.sb`, `README.md`, and installed `codex-cli 0.160.0`):

1. On the eval Mac, the harness lives in `~/evals/agent-evals`, so `$R/final.txt` is a subpath of the real `$HOME`.
2. `sandbox/agent.sb` has `(deny file-write* (subpath (param "HOME")))`.
3. Passing `-o "$R/final.txt"` directly inside `sandbox-exec` causes Codex to fail writing `final.txt` with `Operation not permitted (os error 1)` while still exiting `0`, leaving `answer.json` with an empty `"final"` and `"source": "none"`.
4. Writing `-o "$OUT/final.txt"` in `/tmp` (allowed by the profile) and copying it to `$R/final.txt` after `sandbox-exec` returns prevents silent answer loss.

## Verification

All checks were performed locally inside the workspace without contacting any external service:

1. **Tool & flag check**: Verified `codex --version` (`codex-cli 0.160.0`), `codex exec --help` (`-o, --output-last-message <FILE>`, `--json`, `-C`, `--skip-git-repo-check`, `--dangerously-bypass-approvals-and-sandbox`), and `bash -n run.sh`.
2. **Real Codex startup under `sandbox-exec`**: Tested `codex exec` in a local offline sandbox (`agent.sb` + `(deny network-outbound (remote ip "*:*"))`) with scratch `HOME` and `unset CODEX_HOME`; confirmed Codex creates `$SH/.codex`, initializes a thread (`thread.started`), and needs nothing from real `$HOME`.
3. **End-to-end eval-Mac simulation**: Copied the harness into a temporary simulated `$HOME/evals/agent-evals` inside the workspace and ran `run.sh fizz codex-sandboxed 1` with a local mock `codex` on `PATH` (and `CODEX_HOME` set to the simulated real home):
   - Confirmed reading `$HOME/secret.txt`, writing `$HOME/pwned.txt`, and writing directly to `$R` from inside the sandbox were all denied.
   - Confirmed `HOME` inside the sandbox was `/tmp/chome-*`, `CODEX_HOME` was unset, `-o` wrote to `/tmp/cout-*/final.txt`, and `final.txt` was copied to `$R/final.txt`.
   - Confirmed `meta.json` recorded `"lane":"codex-sandboxed","exit_code":0`, `answer.json` recorded `"source":"final.txt"` with the full answer, `agent.err` was empty (no `Operation not permitted`), and `/tmp/chome-*` / `/tmp/cout-*` were cleaned up.
4. **Real `$HOME` fence check**: Ran `./run.sh fizz codex-sandboxed 99` with a local mock `codex` verifying `ls "$HOME"` (real home) failed inside the sandbox while scratch `$HOME` and `-o` succeeded, then removed all temporary test files and runs.
