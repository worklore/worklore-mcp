# Added `codex-sandboxed` lane to `run.sh`

## What changed

- **`run.sh`**:
  - Added `codex_sandboxed_run()` and wired `codex-sandboxed)` into the lane `case` dispatch and header comments.
  - Runs the same Codex invocation as `codex_run` (`timeout $TO codex exec --skip-git-repo-check --dangerously-bypass-approvals-and-sandbox -C "$W" --json ...`) inside `sandbox-exec -D HOME="$REAL" -f "$D/sandbox/agent.sb"`, matching `kimi_run`.
  - Canonicalizes `REAL` via `cd "$HOME" && pwd -P` so macOS Seatbelt matches the real home path even if `$HOME` traverses a symlink.
  - Uses an empty scratch `HOME` (`SH=$(mktemp -d /tmp/chome-XXXXXX)`) and sets `CODEX_HOME="$SH/.codex"` so Codex stays completely isolated from the real home directory.
  - Avoids the sandboxed `-o` write failure (see `worklore-kit/agents/codex-lost-its-answer-inside-sandbox-exec-and-still-exited-0.md`):
    - Because the harness lives under `$HOME` (`~/evals/agent-evals`), the run folder `$R` falls under `(deny file-write* (subpath (param "HOME")))` in `sandbox/agent.sb`. Passing `-o "$R/final.txt"` inside `sandbox-exec` causes Codex (`codex-cli 0.160.0`) to fail writing `final.txt` with `Operation not permitted (os error 1)` while still exiting `0`, leaving the grader with an empty answer.
    - Instead, `codex_sandboxed_run` creates a scratch output directory `OUT=$(mktemp -d /tmp/cout-XXXXXX)` in `/tmp`, passes `-o "$OUT/final.txt"` inside `sandbox-exec`, copies `$OUT/final.txt` to `$R/final.txt` after `sandbox-exec` returns (if present), and removes both `$SH` and `$OUT`.
    - `agent.log` and `agent.err` remain redirected straight into `$R` because the outer shell opens those file descriptors before `sandbox-exec` starts.
- **`README.md`**: Documented the new `codex-sandboxed` lane.
- **Unchanged**:
  - `sandbox/agent.sb`: Codex authenticates via `CODEX_API_KEY` from the environment and lives outside `$HOME` (`/opt/homebrew/bin/codex`), so nothing in the real home folder needs to be opened.
  - `check_answer.py`: Already reads `final.txt` for all non-`kimi` lanes.

## Verification

- Checked syntax with `bash -n ./run.sh`.
- Verified `codex-cli 0.160.0` runs (`codex --version`) under `sandbox-exec -D HOME="$HOME" -f ./sandbox/agent.sb` with a scratch `HOME`, while accessing the real `$HOME` fails with `Operation not permitted`.
- Ran local end-to-end tests of `./run.sh fizz codex-sandboxed` with a stub `codex` binary and `HOME="$PWD/runs"` (so `$R` lies inside the denied home, matching `~/evals/agent-evals`):
  - Reading real home, writing real home, and writing directly into `$R` from inside the sandbox all failed with `Operation not permitted`.
  - Writing to scratch `HOME`, `CODEX_HOME`, and `-o "$OUT/final.txt"` succeeded.
  - `$R/final.txt` was copied out cleanly, `check_answer.py` produced `"source": "final.txt"` with the full answer, `agent.err` contained no `Operation not permitted`, and the `/tmp/chome-*` / `/tmp/cout-*` scratch directories were removed.
  - Verified a simulated non-zero exit (`rc=7`) without `final.txt` preserved `exit_code: 7` in `meta.json` and cleaned up cleanly.
