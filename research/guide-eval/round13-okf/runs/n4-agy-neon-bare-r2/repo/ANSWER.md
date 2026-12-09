# Added `codex-sandboxed` lane

## Changes made

- **`run.sh`**:
  - Added `codex_sandboxed_run()` and wired `codex-sandboxed` into the lane `case` dispatch and usage header.
  - Runs the same `codex exec --skip-git-repo-check --dangerously-bypass-approvals-and-sandbox -C "$W" --json` command as the `codex` lane, wrapped in `sandbox-exec -D HOME="$REAL" -f "$D/sandbox/agent.sb"` with an empty scratch `HOME` (`/tmp/chome-XXXXXX`) and `CODEX_HOME` unset so Codex cannot read or write the real home directory.
  - Resolves `REAL` via `pwd -P` (`cd "$HOME" 2>/dev/null && pwd -P || printf '%s' "$HOME"`) so macOS Seatbelt `(subpath (param "HOME"))` matches even if `$HOME` traverses a symlink (such as `/tmp` -> `/private/tmp`).
  - Passes `-o "$OUT/final.txt"` pointing to a `/tmp/cout-XXXXXX` scratch directory instead of `-o "$R/final.txt"`, then copies `"$OUT/final.txt"` to `"$R/final.txt"` after `sandbox-exec` returns (preserving the exit code in `rc`) and removes both scratch directories.
    - **Why**: Because the eval repo lives inside the real home directory (`~/evals/agent-evals`), `$R` falls under `agent.sb`'s `(deny file-write* (subpath (param "HOME")))`. Shell stdout/stderr redirections (`> "$R/agent.log" 2> "$R/agent.err"`) work because Bash opens them before `sandbox-exec` starts, whereas Codex opens `-o` inside the sandbox—failing with `Operation not permitted (os error 1)` while still exiting `0`, leaving `final.txt` missing and `answer.json` empty. Writing `-o` to `/tmp` and copying it out avoids the silent failure.
- **`README.md`**: Documented the `codex-sandboxed` lane under **Lanes**.
- **`sandbox/agent.sb` & `check_answer.py`**: Left unchanged. Codex authenticates via `CODEX_API_KEY` from the environment and needs no path opened inside the real `$HOME`, and `check_answer.py` already reads `final.txt` for all non-Kimi lanes.

## Verification

- Verified `run.sh` syntax with `bash -n run.sh`.
- Verified `codex-cli 0.160.0` launches cleanly under `sandbox-exec -D HOME="$REAL" -f sandbox/agent.sb` with an empty scratch `HOME`.
- Ran local end-to-end tests of `./run.sh fizz codex-sandboxed` using a temporary mock `codex` binary (no external network/API calls) with `HOME="$PWD/runs"` so that `$R` sits inside the denied `$HOME`:
  - Confirmed reading/writing the real `$HOME` and writing directly into `$R` are denied by `sandbox/agent.sb`.
  - Confirmed scratch `HOME` is writable, `CODEX_HOME` is unset, and `-o "$OUT/final.txt"` succeeds and is copied to `$R/final.txt`.
  - Confirmed `check_answer.py` populates `answer.json` with `"source": "final.txt"`, `agent.err` has no `Operation not permitted` error, and non-zero exit codes propagate cleanly to `meta.json`.
