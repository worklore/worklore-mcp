# Added `codex-sandboxed` lane to `run.sh`

## What changed

- **`run.sh`**:
  - Added `codex_sandboxed_run()` and wired `codex-sandboxed` into the lane `case` statement and header comment.
  - Runs the same Codex CLI invocation as `codex_run` (`timeout $TO codex exec --skip-git-repo-check --dangerously-bypass-approvals-and-sandbox -C "$W" --json ... "$P"`) inside `sandbox-exec -D HOME="$REAL" -f "$D/sandbox/agent.sb"` with an empty scratch `HOME` (`SH=$(mktemp -d /tmp/chome-XXXXXX)`), matching the `kimi` lane.
  - Canonicalizes the real home path with `REAL="$(cd "$HOME" && pwd -P)"` so Seatbelt `(subpath (param "HOME"))` matches reliably even if `$HOME` contains a symlink or trailing slash.
  - Unsets `CODEX_HOME` in the subshell so Codex uses `$SH/.codex` instead of trying to access a caller-configured path under the real home (which would fail with `Operation not permitted`).
  - Points Codex's `-o` (`--output-last-message`) flag at a separate scratch folder in `/tmp` (`OUT=$(mktemp -d /tmp/cout-XXXXXX)`, `-o "$OUT/final.txt"`) instead of `$R/final.txt`, then copies `$OUT/final.txt` to `$R/final.txt` after `sandbox-exec` returns and removes both `$SH` and `$OUT`.
    - **Why**: On the eval Mac, the repo lives in `~/evals/agent-evals`, so `$R` (`$D/runs/...`) is inside `$REAL` and denied by `(deny file-write* (subpath (param "HOME")))` in `sandbox/agent.sb`. Passing `-o "$R/final.txt"` directly causes Codex (`codex-cli 0.160.0`) to fail writing `final.txt` with `Operation not permitted (os error 1)` while still exiting 0, leaving `answer.json` empty.
    - Stdout and stderr (`> "$R/agent.log" 2> "$R/agent.err"`) stay redirected straight into `$R` because the shell opens those file descriptors outside `sandbox-exec`.
- **`README.md`**: Documented the new `codex-sandboxed` lane alongside `codex` and `kimi`.
- **`sandbox/agent.sb` and `check_answer.py`**: Left unchanged. Codex authenticates via `CODEX_API_KEY` from the environment and its binary lives under `/opt/homebrew`, so `sandbox/agent.sb` needs no new allowances under the real home. `check_answer.py` already reads `final.txt` for non-`kimi` lanes.

## Verification

1. Checked `bash -n run.sh` and confirmed `codex --version` (`codex-cli 0.160.0`) and `codex exec --help` (`-o, --output-last-message <FILE>`).
2. Verified the real `codex --version` runs cleanly under `sandbox-exec -D HOME="$REAL" -f sandbox/agent.sb` with scratch `HOME` and `unset CODEX_HOME`, with no `Operation not permitted` warnings.
3. Ran an end-to-end test in a simulated `~/evals/agent-evals` directory (so `$R` is under the denied `HOME`) using a local mock `codex` binary (no external network calls):
   - Confirmed reading from and writing to the real `HOME` — including writing directly into `$R` — were denied inside the sandbox.
   - Confirmed `HOME` was `/tmp/chome-*`, `CODEX_HOME` was unset, and `-o` wrote to `/tmp/cout-*/final.txt`.
   - Confirmed `$R/final.txt` was copied out after `sandbox-exec` exited, `$R/answer.json` resolved `"source": "final.txt"` with the full answer, `$R/meta.json` recorded `"lane": "codex-sandboxed"` and `"exit_code": 0`, and `$R/agent.err` contained no `Operation not permitted` lines.
