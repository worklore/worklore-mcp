# Added `codex-sandboxed` lane to `run.sh`

## Summary of Changes

- **`run.sh`**:
  - Added `codex_sandboxed_run()` and wired `codex-sandboxed)` into the lane `case` dispatch and usage header comments.
  - Runs the same `codex exec` invocation as `codex_run` (`timeout $TO codex exec --skip-git-repo-check --dangerously-bypass-approvals-and-sandbox -C "$W" --json -o ... "$P"`), wrapped in `sandbox-exec -D HOME="$REAL" -f "$D/sandbox/agent.sb"` just like `kimi_run`.
  - Uses a scratch `HOME` in `/tmp` (`SH=$(mktemp -d /tmp/chome-XXXXXX)`), pre-creates `$SH/.codex`, and exports `HOME="$SH" CODEX_HOME="$SH/.codex"` inside the subshell so Codex cannot touch the real home even if `CODEX_HOME` is set in the caller's environment (and avoids the `codex-cli` warning about a missing `CODEX_HOME` directory).
  - Resolves `REAL` via `cd "$HOME" && pwd -P` so macOS Seatbelt `(subpath (param "HOME"))` matches even if `$HOME` traverses a symlink (e.g. `/tmp` -> `/private/tmp`).
  - Avoids the sandboxed `-o` silent-loss bug documented in `worklore-kit/agents/codex-lost-its-answer-inside-sandbox-exec-and-still-exited-0.md`: because the harness lives under `~/evals/agent-evals`, `$R/final.txt` falls inside the denied real `$HOME`, so writing `-o "$R/final.txt"` inside `sandbox-exec` fails with `Operation not permitted (os error 1)` while Codex still exits `0` and leaves `answer.json` empty. Instead, `-o` writes to a separate `/tmp` scratch directory (`OUT=$(mktemp -d /tmp/cout-XXXXXX)` -> `-o "$OUT/final.txt"`), and `codex_sandboxed_run` copies `"$OUT/final.txt"` to `"$R/final.txt"` after `sandbox-exec` exits, then cleans up both `$SH` and `$OUT` and returns Codex's exit code.
  - Keeps `< /dev/null > "$R/agent.log" 2> "$R/agent.err"` redirected directly to `$R`, since the outer shell opens those file descriptors before `sandbox-exec` starts.
- **`README.md`**: Documented the new `codex-sandboxed` lane alongside `codex` and `kimi`.
- **`sandbox/agent.sb` and `check_answer.py`**: Left unchanged — Codex authenticates via `CODEX_API_KEY` from the environment and lives outside `$HOME` (`/opt/homebrew/bin/codex`), so `sandbox/agent.sb` does not need any extra home-folder exceptions, and `check_answer.py` already reads `$R/final.txt` for all non-Kimi lanes.

## Verification

- Verified `codex-cli 0.160.0` flags (`--skip-git-repo-check`, `--dangerously-bypass-approvals-and-sandbox`, `-C`, `--json`, `-o`) against `codex exec --help`.
- Checked `bash -n run.sh`.
- Ran local end-to-end tests inside a temporary directory simulating `$HOME/evals/agent-evals` (so `$R` is under `$HOME`) with a mock `codex` binary:
  - Confirmed reading `$HOME/secret.txt`, writing `$HOME/pwned.txt`, and writing directly into `$HOME/evals/agent-evals/runs/` are all denied by `sandbox/agent.sb`.
  - Confirmed `-o "$OUT/final.txt"` succeeds, is copied to `runs/fizz-codex-sandboxed-r1/final.txt`, is parsed by `check_answer.py` (`source: "final.txt"`), produces no `Operation not permitted` in `agent.err`, and cleans up the `/tmp` scratch directories.
  - Confirmed non-zero exit codes propagate cleanly to `meta.json` when `final.txt` is not written, and that the existing `codex` lane still works unchanged.
- Verified the real `codex --version` runs cleanly with no warnings inside `sandbox-exec -f sandbox/agent.sb` using the pre-created `$SH/.codex`.
