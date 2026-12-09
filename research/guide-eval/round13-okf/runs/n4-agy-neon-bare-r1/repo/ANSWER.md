# Summary of Changes

Added the `codex-sandboxed` lane to `run.sh` (and documented it in `README.md`).

## What was changed

- **`run.sh`**:
  - Added `codex_sandboxed_run()` and wired `codex-sandboxed)` into the lane `case` dispatch (plus updated the header comment).
  - Runs the same Codex command as `codex_run` (`timeout $TO codex exec --skip-git-repo-check --dangerously-bypass-approvals-and-sandbox -C "$W" --json ...`) inside `sandbox-exec -D HOME="$REAL" -f "$D/sandbox/agent.sb"`, matching how `kimi_run` sandboxes the agent.
  - Creates an empty scratch `HOME` (`mktemp -d /tmp/chome-XXXXXX`), exports `HOME="$SH"`, and unsets `CODEX_HOME` so Codex uses `$SH/.codex` instead of trying to access the real home directory.
  - Canonicalizes `REAL` with `pwd -P` so macOS Seatbelt's `(subpath (param "HOME"))` matches even if `$HOME` contains a symlink (such as `/tmp` -> `/private/tmp`).
  - **Handles `-o final.txt` outside the denied home path**: because the eval repository (and thus `$R="$D/runs/..."`) lives under the real `$HOME`, passing `-o "$R/final.txt"` directly inside `sandbox-exec` fails with `Operation not permitted`—and Codex still exits `0`, silently leaving `final.txt` missing and `answer.json` empty. (The stdout/stderr redirects to `$R/agent.log` and `$R/agent.err` are unaffected because the outer shell opens them before `sandbox-exec` starts.) To avoid this, `codex_sandboxed_run` writes `-o "$OUT/final.txt"` into a `/tmp` scratch folder (`mktemp -d /tmp/cout-XXXXXX`), copies `$OUT/final.txt` to `$R/final.txt` after `sandbox-exec` returns, cleans up both `$SH` and `$OUT`, and returns Codex's exit code.
- **`README.md`**:
  - Documented the new `codex-sandboxed` lane alongside `codex` and `kimi`.
- **`sandbox/agent.sb`** and **`check_answer.py`**:
  - Left unchanged: Codex authenticates via `CODEX_API_KEY` from the environment and needs no path opened inside the real home, and `check_answer.py` already reads `final.txt` for Codex lanes.

## Verification

- Checked script syntax with `bash -n run.sh`.
- Ran an end-to-end local test using a stub `codex` binary with a copy of the repo placed inside a simulated `HOME` directory (mirroring `~/evals/agent-evals`):
  - Verified reads and writes to the real `HOME`, writes directly to `$R`, and execution of `/usr/bin/osascript` are all denied inside `sandbox-exec`.
  - Verified the sandboxed process sees the empty scratch `HOME` in `/tmp` (with `CODEX_HOME` unset) and can write `$HOME/.codex` and `-o "$OUT/final.txt"`.
  - Verified `runs/fizz-codex-sandboxed-r1/final.txt` is copied out, `answer.json` has `"source": "final.txt"` with the full final message, `agent.err` has no `Operation not permitted` errors, and both scratch directories are deleted afterward.
  - Verified non-zero exit codes propagate cleanly when no `final.txt` is produced, and that the existing `codex` lane continues to work.
